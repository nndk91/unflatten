#!/usr/bin/env python3
"""
Batch Processor for Sheet Metal Unfolding
Processes multiple STEP files and generates a summary report
"""

import streamlit as st
import sys
import os
import json
import pandas as pd
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="Batch Sheet Metal Processor",
    page_icon="📦",
    layout="wide"
)

st.title("📦 Batch Sheet Metal Processor")
st.markdown("""
Process multiple STEP files at once and generate a summary report.
All files will use the same parameters (thickness, K-factor, margin).
""")

# Sidebar parameters
st.sidebar.header("⚙️ Batch Parameters")

thickness = st.sidebar.number_input(
    "Sheet Thickness (mm)",
    min_value=0.1,
    max_value=50.0,
    value=1.0,
    step=0.1
)

k_factor = st.sidebar.number_input(
    "K-Factor",
    min_value=0.0,
    max_value=2.0,
    value=1.0,
    step=0.01
)

margin = st.sidebar.number_input(
    "Material Margin (mm)",
    min_value=0.0,
    max_value=100.0,
    value=5.0,
    step=1.0
)

k_factor_standard = st.sidebar.selectbox(
    "K-Factor Standard",
    options=["ansi", "din"],
    index=0
)

# Multiple file upload
uploaded_files = st.file_uploader(
    "📁 Upload Multiple STEP Files",
    type=['stp', 'step'],
    accept_multiple_files=True,
    help="Select multiple STEP files to process"
)

if uploaded_files:
    st.write(f"📎 {len(uploaded_files)} file(s) selected")
    
    # Show file list
    with st.expander("View Selected Files"):
        for f in uploaded_files:
            st.write(f"- {f.name} ({f.size / 1024:.1f} KB)")
    
    if st.button("▶️ Process All Files", type="primary", use_container_width=True):
        # Setup FreeCAD environment
        freecad_path = "/Applications/FreeCAD.app/Contents/Resources/lib"
        freecad_mod = "/Applications/FreeCAD.app/Contents/Resources/Mod"
        sheetmetal_path = os.path.expanduser("~/Library/Application Support/FreeCAD/Mod/sheetmetal")
        
        if freecad_path not in sys.path:
            sys.path.insert(0, freecad_path)
        if freecad_mod not in sys.path:
            sys.path.insert(0, freecad_mod)
        if sheetmetal_path not in sys.path:
            sys.path.insert(0, sheetmetal_path)
        
        import FreeCAD
        import Part
        import SheetMetalTools
        import SheetMetalNewUnfolder
        from SheetMetalNewUnfolder import BendAllowanceCalculator, getUnfold
        
        results_list = []
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        for idx, uploaded_file in enumerate(uploaded_files):
            progress = (idx + 1) / len(uploaded_files)
            progress_bar.progress(int(progress * 100))
            status_text.text(f"Processing {idx + 1}/{len(uploaded_files)}: {uploaded_file.name}...")
            
            import tempfile
            
            # Save temp file
            with tempfile.NamedTemporaryFile(delete=False, suffix='.stp') as tmp_file:
                tmp_file.write(uploaded_file.getvalue())
                temp_path = tmp_file.name
            
            try:
                # Process file
                doc = FreeCAD.newDocument(f"BatchDoc_{idx}")
                Part.insert(temp_path, doc.Name)
                
                shape_obj = None
                for obj in doc.Objects:
                    if hasattr(obj, 'Shape') and obj.Shape.Solids:
                        shape_obj = obj
                        break
                
                if shape_obj is None:
                    results_list.append({
                        "filename": uploaded_file.name,
                        "status": "Error: No solid found",
                        "blank_length": None,
                        "blank_width": None,
                        "metal_length": None,
                        "metal_width": None,
                        "scrap_percentage": None
                    })
                else:
                    # Find largest face
                    faces = shape_obj.Shape.Faces
                    largest_face_idx = 0
                    largest_area = 0
                    for i, face in enumerate(faces):
                        area = face.Area
                        if area > largest_area:
                            largest_area = area
                            largest_face_idx = i
                    
                    base_face_name = f"Face{largest_face_idx + 1}"
                    
                    # Unfold
                    bac = BendAllowanceCalculator.from_single_value(k_factor, k_factor_standard)
                    sel_face, unfolded_shape, bend_lines, root_normal, bend_infodata = getUnfold(
                        bac, shape_obj, base_face_name
                    )
                    
                    if unfolded_shape is None:
                        results_list.append({
                            "filename": uploaded_file.name,
                            "status": "Error: Unfold failed",
                            "blank_length": None,
                            "blank_width": None,
                            "metal_length": None,
                            "metal_width": None,
                            "scrap_percentage": None
                        })
                    else:
                        bbox = unfolded_shape.BoundBox
                        blank_length = bbox.XLength
                        blank_width = bbox.YLength
                        unfolded_area = unfolded_shape.Area
                        
                        metal_length = blank_length + (2 * margin)
                        metal_width = blank_width + (2 * margin)
                        metal_area = metal_length * metal_width
                        
                        scrap_area = max(0.0, metal_area - unfolded_area)
                        scrap_percentage = max(0.0, (scrap_area / metal_area) * 100) if metal_area > 0 else 0
                        
                        bend_count = len(bend_lines.Edges) if bend_lines and hasattr(bend_lines, 'Edges') else 0
                        
                        results_list.append({
                            "filename": uploaded_file.name,
                            "status": "Success",
                            "blank_length": round(blank_length, 2),
                            "blank_width": round(blank_width, 2),
                            "blank_area": round(blank_length * blank_width, 2),
                            "metal_length": round(metal_length, 2),
                            "metal_width": round(metal_width, 2),
                            "metal_area": round(metal_area, 2),
                            "scrap_area": round(scrap_area, 2),
                            "scrap_percentage": round(scrap_percentage, 2),
                            "bend_count": bend_count,
                            "volume": round(shape_obj.Shape.Volume, 2)
                        })
                
                FreeCAD.closeDocument(doc.Name)
                
            except Exception as e:
                results_list.append({
                    "filename": uploaded_file.name,
                    "status": f"Error: {str(e)}",
                    "blank_length": None,
                    "blank_width": None,
                    "metal_length": None,
                    "metal_width": None,
                    "scrap_percentage": None
                })
            finally:
                if os.path.exists(temp_path):
                    os.unlink(temp_path)
        
        progress_bar.empty()
        status_text.empty()
        
        # Display results
        st.success(f"✅ Processing complete! {len([r for r in results_list if 'Success' in r['status']])}/{len(uploaded_files)} successful")
        
        df = pd.DataFrame(results_list)
        st.dataframe(df, use_container_width=True)
        
        # Summary statistics
        st.subheader("📊 Summary Statistics")
        success_results = [r for r in results_list if 'Success' in r['status']]
        
        if success_results:
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                total_metal_area = sum(r['metal_area'] for r in success_results)
                st.metric("Total Metal Area", f"{total_metal_area:.0f} mm²")
            
            with col2:
                total_scrap = sum(r['scrap_area'] for r in success_results)
                st.metric("Total Scrap", f"{total_scrap:.0f} mm²")
            
            with col3:
                avg_scrap = sum(r['scrap_percentage'] for r in success_results) / len(success_results)
                st.metric("Avg Scrap %", f"{avg_scrap:.1f}%")
            
            with col4:
                total_bends = sum(r['bend_count'] for r in success_results)
                st.metric("Total Bends", f"{total_bends}")
        
        # Export options
        st.subheader("💾 Export Results")
        
        # CSV
        csv = df.to_csv(index=False)
        st.download_button(
            label="📥 Download CSV",
            data=csv,
            file_name="batch_unfold_results.csv",
            mime="text/csv"
        )
        
        # JSON
        json_data = {
            "parameters": {
                "thickness_mm": thickness,
                "k_factor": k_factor,
                "margin_mm": margin,
                "standard": k_factor_standard
            },
            "results": results_list
        }
        st.download_button(
            label="📥 Download JSON",
            data=json.dumps(json_data, indent=2),
            file_name="batch_unfold_results.json",
            mime="application/json"
        )

else:
    st.info("👆 Upload multiple STEP files to process them in batch.")
