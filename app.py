"""
Sheet Metal Unfolding Application
Using FreeCAD and SheetMetal Workbench
"""

import streamlit as st
import sys
import os
import tempfile
import json
import base64
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="Sheet Metal Unfolder",
    page_icon="🔧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #FF6B35;
    }
    .metric-card {
        background-color: #f0f2f6;
        border-radius: 10px;
        padding: 20px;
        border-left: 5px solid #FF6B35;
    }
    .result-header {
        color: #2E86AB;
        font-weight: bold;
    }
    .view-container {
        background-color: #1a1a1a;
        border-radius: 10px;
        padding: 10px;
    }
</style>
""", unsafe_allow_html=True)

# Title and description
st.markdown('<p class="main-header">🔧 Sheet Metal Unfolding Calculator</p>', unsafe_allow_html=True)
st.markdown("""
Upload a 3D **STEP (.stp/.step)** file to unfold the sheet metal design and calculate:
- **📐 Blank Size**: The flat pattern dimensions
- **🟫 Metal Size**: Required sheet metal size with margins  
- **♻️ Scrap**: Calculated waste material
- **👁️ 3D Visualization**: View original and unfolded shapes
""")

# Sidebar for parameters
st.sidebar.header("⚙️ Parameters")

# Manual inputs
thickness = st.sidebar.number_input(
    "Sheet Thickness (mm)",
    min_value=0.1,
    max_value=50.0,
    value=1.0,
    step=0.1,
    format="%.2f",
    help="Enter the sheet metal thickness in millimeters"
)

k_factor = st.sidebar.number_input(
    "K-Factor",
    min_value=0.0,
    max_value=2.0,
    value=1.0,
    step=0.01,
    format="%.3f",
    help="Bend allowance factor (default: 1.0 = bend line at outer surface)"
)

margin = st.sidebar.number_input(
    "Material Margin (mm)",
    min_value=0.0,
    max_value=100.0,
    value=5.0,
    step=1.0,
    format="%.1f",
    help="Extra margin added to blank size for cutting/trimming"
)

k_factor_standard = st.sidebar.selectbox(
    "K-Factor Standard",
    options=["ansi", "din"],
    index=0,
    help="ANSI or DIN standard for K-factor calculation"
)

# Visualization options
st.sidebar.markdown("---")
st.sidebar.subheader("👁️ Visualization")
viewer_mode = st.sidebar.radio(
    "Viewer Mode",
    options=["STL Export", "Matplotlib"],
    index=0,
    help="Choose 3D viewer: STL Export (download files) or Matplotlib (inline preview)"
)

# Material presets
st.sidebar.markdown("---")
st.sidebar.subheader("📋 Material Presets")
preset = st.sidebar.selectbox(
    "Quick Select Material",
    options=["Custom", "Steel (soft)", "Steel (hard)", "Aluminum", "Stainless Steel"],
    index=0,
    help="Select a preset to auto-populate typical values"
)

if preset == "Steel (soft)":
    st.sidebar.info("K-Factor: 0.42 | Typical for mild steel")
elif preset == "Steel (hard)":
    st.sidebar.info("K-Factor: 0.50 | For harder steel grades")
elif preset == "Aluminum":
    st.sidebar.info("K-Factor: 0.33 | For aluminum alloys")
elif preset == "Stainless Steel":
    st.sidebar.info("K-Factor: 0.50 | For stainless steel")

st.sidebar.markdown("---")
with st.sidebar.expander("ℹ️ About K-Factor"):
    st.markdown("""
    **K-Factor Values:**
    - **1.0**: Bend line at outer surface
    - **0.5**: Bend line at neutral axis (middle)
    - **0.0**: Bend line at inner surface
    
    **Typical Values:**
    - Soft materials (Al): 0.33-0.5
    - Steel: 0.4-0.5
    - Hard materials: 0.5-0.6
    """)

# File upload
uploaded_file = st.file_uploader(
    "📁 Upload STEP File (.stp / .step)",
    type=['stp', 'step'],
    help="Upload a 3D STEP file of your sheet metal part"
)

# Initialize session state
if 'results' not in st.session_state:
    st.session_state.results = None
if 'processing' not in st.session_state:
    st.session_state.processing = False
if 'original_stl' not in st.session_state:
    st.session_state.original_stl = None
if 'unfolded_stl' not in st.session_state:
    st.session_state.unfolded_stl = None
if 'original_fig' not in st.session_state:
    st.session_state.original_fig = None
if 'unfolded_fig' not in st.session_state:
    st.session_state.unfolded_fig = None


def shape_to_matplotlib_fig(shape, title="3D Shape", color='lightblue', figsize=(6, 5)):
    """Convert FreeCAD shape to matplotlib figure"""
    import numpy as np
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d import Axes3D
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    
    fig = plt.figure(figsize=figsize)
    ax = fig.add_subplot(111, projection='3d')
    
    vertices = []
    faces_list = []
    vertex_map = {}
    
    for face in shape.Faces:
        try:
            triangulation = face.tessellate(0.5)
            if triangulation:
                points, triangles = triangulation
                face_indices = []
                for point in points:
                    key = (round(point.x, 3), round(point.y, 3), round(point.z, 3))
                    if key not in vertex_map:
                        vertex_map[key] = len(vertices)
                        vertices.append([point.x, point.y, point.z])
                    face_indices.append(vertex_map[key])
                
                for triangle in triangles:
                    if len(triangle) == 3:
                        faces_list.append([face_indices[i] for i in triangle])
        except:
            pass
    
    vertices = np.array(vertices)
    
    if len(vertices) > 0 and len(faces_list) > 0:
        verts = [[vertices[idx] for idx in face] for face in faces_list]
        poly3d = Poly3DCollection(verts, alpha=0.7, facecolor=color, edgecolor='black', linewidth=0.3)
        ax.add_collection3d(poly3d)
        
        bbox = shape.BoundBox
        max_range = max(bbox.XLength, bbox.YLength, bbox.ZLength) / 2
        cx = (bbox.XMax + bbox.XMin) / 2
        cy = (bbox.YMax + bbox.YMin) / 2
        cz = (bbox.ZMax + bbox.ZMin) / 2
        
        ax.set_xlim(cx - max_range, cx + max_range)
        ax.set_ylim(cy - max_range, cy + max_range)
        ax.set_zlim(cz - max_range, cz + max_range)
    
    ax.set_xlabel('X (mm)', fontsize=8)
    ax.set_ylabel('Y (mm)', fontsize=8)
    ax.set_zlabel('Z (mm)', fontsize=8)
    ax.set_title(title, fontsize=10)
    ax.view_init(elev=30, azim=45)
    
    plt.tight_layout()
    return fig


# Process button
if uploaded_file is not None:
    st.markdown("---")
    
    # Save uploaded file temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix='.stp') as tmp_file:
        tmp_file.write(uploaded_file.getvalue())
        temp_path = tmp_file.name
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("📄 File Information")
        st.write(f"**Filename:** `{uploaded_file.name}`")
        st.write(f"**Size:** {uploaded_file.size / 1024:.2f} KB")
        st.write(f"**Thickness:** {thickness} mm")
        st.write(f"**K-Factor:** {k_factor}")
        st.write(f"**Standard:** {k_factor_standard.upper()}")
        st.write(f"**Margin:** {margin} mm")
    
    with col2:
        st.subheader("🚀 Processing")
        
        process_button = st.button(
            "▶️ Unfold & Calculate", 
            type="primary", 
            use_container_width=True,
            disabled=st.session_state.processing
        )
        
        if process_button:
            st.session_state.processing = True
            st.session_state.results = None
            st.session_state.original_stl = None
            st.session_state.unfolded_stl = None
            st.session_state.original_fig = None
            st.session_state.unfolded_fig = None
            
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            try:
                # Add FreeCAD paths
                status_text.text("Initializing FreeCAD...")
                progress_bar.progress(10)
                
                freecad_path = "/Applications/FreeCAD.app/Contents/Resources/lib"
                freecad_mod = "/Applications/FreeCAD.app/Contents/Resources/Mod"
                sheetmetal_path = os.path.expanduser("~/Library/Application Support/FreeCAD/Mod/sheetmetal")
                
                if freecad_path not in sys.path:
                    sys.path.insert(0, freecad_path)
                if freecad_mod not in sys.path:
                    sys.path.insert(0, freecad_mod)
                if sheetmetal_path not in sys.path:
                    sys.path.insert(0, sheetmetal_path)
                
                # Import FreeCAD
                status_text.text("Loading FreeCAD modules...")
                progress_bar.progress(20)
                
                import FreeCAD
                import Part
                import Mesh
                
                # Import SheetMetal modules
                import SheetMetalTools
                import SheetMetalNewUnfolder
                from SheetMetalNewUnfolder import BendAllowanceCalculator, getUnfold
                
                # Create a new document
                status_text.text("Creating FreeCAD document...")
                progress_bar.progress(30)
                
                doc = FreeCAD.newDocument("UnfoldDoc")
                
                # Import the STEP file
                status_text.text(f"Importing {uploaded_file.name}...")
                progress_bar.progress(40)
                
                Part.insert(temp_path, doc.Name)
                
                # Get the imported shape (assume first solid object)
                shape_obj = None
                for obj in doc.Objects:
                    if hasattr(obj, 'Shape') and obj.Shape.Solids:
                        shape_obj = obj
                        break
                
                if shape_obj is None:
                    st.error("❌ No solid shape found in the STEP file!")
                    st.info("Make sure the file contains a valid 3D solid model.")
                else:
                    status_text.text("Analyzing geometry...")
                    progress_bar.progress(50)
                    
                    # Get the shape
                    shape = shape_obj.Shape
                    
                    # Generate matplotlib figure for original shape
                    if viewer_mode == "Matplotlib":
                        try:
                            import matplotlib
                            matplotlib.use('Agg')
                            import matplotlib.pyplot as plt
                            st.session_state.original_fig = shape_to_matplotlib_fig(
                                shape, "Original 3D Shape", 'lightblue'
                            )
                        except Exception as e:
                            st.warning(f"Could not generate original 3D preview: {e}")
                    
                    # Export original shape to STL
                    original_stl_path = temp_path.replace('.stp', '_original.stl')
                    try:
                        mesh = Mesh.Mesh(shape.tessellate(0.1))
                        mesh.write(original_stl_path)
                        with open(original_stl_path, 'rb') as f:
                            st.session_state.original_stl = f.read()
                    except Exception as e:
                        pass
                    
                    # Find the largest face as the base face for unfolding
                    faces = shape.Faces
                    if len(faces) == 0:
                        st.error("❌ No faces found in the shape!")
                    else:
                        # Find the face with largest area (usually the base)
                        largest_face_idx = 0
                        largest_area = 0
                        for i, face in enumerate(faces):
                            area = face.Area
                            if area > largest_area:
                                largest_area = area
                                largest_face_idx = i
                        
                        base_face_name = f"Face{largest_face_idx + 1}"
                        
                        status_text.text("Unfolding sheet metal part...")
                        progress_bar.progress(70)
                        
                        # Create BendAllowanceCalculator with manual K-factor
                        bac = BendAllowanceCalculator.from_single_value(k_factor, k_factor_standard)
                        
                        # Perform unfolding
                        try:
                            sel_face, unfolded_shape, bend_lines, root_normal, bend_infodata = getUnfold(
                                bac, shape_obj, base_face_name
                            )
                            
                            if unfolded_shape is None:
                                st.error("❌ Unfolding failed!")
                                st.info("The part may not be suitable for sheet metal unfolding. Make sure it has recognizable bends and flat faces.")
                            else:
                                status_text.text("Generating 3D views...")
                                progress_bar.progress(85)
                                
                                # Generate matplotlib figure for unfolded shape
                                if viewer_mode == "Matplotlib":
                                    try:
                                        st.session_state.unfolded_fig = shape_to_matplotlib_fig(
                                            unfolded_shape, "Unfolded Flat Pattern", 'lightgreen'
                                        )
                                    except Exception as e:
                                        st.warning(f"Could not generate unfolded 3D preview: {e}")
                                
                                # Export unfolded shape to STL
                                unfolded_stl_path = temp_path.replace('.stp', '_unfolded.stl')
                                try:
                                    unfolded_mesh = Mesh.Mesh(unfolded_shape.tessellate(0.1))
                                    unfolded_mesh.write(unfolded_stl_path)
                                    with open(unfolded_stl_path, 'rb') as f:
                                        st.session_state.unfolded_stl = f.read()
                                except Exception as e:
                                    pass
                                
                                status_text.text("Calculating dimensions...")
                                progress_bar.progress(90)
                                
                                # Calculate bounding box of unfolded shape
                                bbox = unfolded_shape.BoundBox
                                
                                # Calculate blank dimensions
                                blank_length = bbox.XLength
                                blank_width = bbox.YLength
                                blank_area = blank_length * blank_width
                                
                                # Calculate unfolded shape actual area
                                unfolded_area = unfolded_shape.Area
                                
                                # Calculate metal size with margin
                                metal_length = blank_length + (2 * margin)
                                metal_width = blank_width + (2 * margin)
                                metal_area = metal_length * metal_width
                                
                                # Calculate scrap (ensure non-negative)
                                scrap_area = max(0.0, metal_area - unfolded_area)
                                scrap_percentage = max(0.0, (scrap_area / metal_area) * 100) if metal_area > 0 else 0
                                
                                # Bend count
                                bend_count = len(bend_lines.Edges) if bend_lines and hasattr(bend_lines, 'Edges') else 0
                                
                                # Store results
                                st.session_state.results = {
                                    "filename": uploaded_file.name,
                                    "blank_length": blank_length,
                                    "blank_width": blank_width,
                                    "blank_area": blank_area,
                                    "unfolded_area": unfolded_area,
                                    "metal_length": metal_length,
                                    "metal_width": metal_width,
                                    "metal_area": metal_area,
                                    "scrap_area": scrap_area,
                                    "scrap_percentage": scrap_percentage,
                                    "thickness": thickness,
                                    "k_factor": k_factor,
                                    "bend_count": bend_count,
                                    "original_volume": shape.Volume,
                                    "original_area": shape.Area,
                                    "base_face": base_face_name,
                                    "base_face_area": largest_area
                                }
                                
                                progress_bar.progress(100)
                                status_text.text("✅ Complete!")
                                st.success("✅ Unfolding completed successfully!")
                                
                        except Exception as e:
                            st.error(f"❌ Unfolding error: {str(e)}")
                            st.info("Try adjusting the K-factor or check if the part is a valid sheet metal design.")
                            
                # Clean up
                FreeCAD.closeDocument(doc.Name)
                
            except ImportError as e:
                st.error(f"❌ FreeCAD import error: {str(e)}")
                st.warning("Make sure FreeCAD is installed at /Applications/FreeCAD.app")
                st.info("If FreeCAD is installed elsewhere, update the paths in the launcher script.")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
                import traceback
                with st.expander("Debug Details"):
                    st.code(traceback.format_exc())
            finally:
                # Clean up temp files
                for f in [temp_path, temp_path.replace('.stp', '_original.stl'), temp_path.replace('.stp', '_unfolded.stl')]:
                    if os.path.exists(f):
                        try:
                            os.unlink(f)
                        except:
                            pass
                st.session_state.processing = False
    
    # Display 3D Views
    has_3d_content = (
        (viewer_mode == "STL Export" and (st.session_state.original_stl or st.session_state.unfolded_stl)) or
        (viewer_mode == "Matplotlib" and (st.session_state.original_fig or st.session_state.unfolded_fig))
    )
    
    if has_3d_content:
        st.markdown("---")
        st.subheader("👁️ 3D Visualization")
        
        view_col1, view_col2 = st.columns(2)
        
        with view_col1:
            st.markdown("**📦 Original 3D Shape**")
            
            if viewer_mode == "Matplotlib" and st.session_state.original_fig:
                st.pyplot(st.session_state.original_fig)
            elif st.session_state.original_stl:
                st.info("Original 3D shape exported to STL (see download below)")
            else:
                st.info("Original 3D view not available")
            
            if st.session_state.original_stl:
                st.download_button(
                    label="📥 Download Original STL",
                    data=st.session_state.original_stl,
                    file_name=f"{uploaded_file.name.replace('.stp', '').replace('.step', '').replace('.STP', '').replace('.STEP', '')}_original.stl",
                    mime="application/octet-stream",
                    use_container_width=True
                )
        
        with view_col2:
            st.markdown("**📐 Unfolded Shape (Flat Pattern)**")
            
            if viewer_mode == "Matplotlib" and st.session_state.unfolded_fig:
                st.pyplot(st.session_state.unfolded_fig)
            elif st.session_state.unfolded_stl:
                st.info("Unfolded shape exported to STL (see download below)")
            else:
                st.info("Unfolded 3D view not available")
            
            if st.session_state.unfolded_stl:
                st.download_button(
                    label="📥 Download Unfolded STL",
                    data=st.session_state.unfolded_stl,
                    file_name=f"{uploaded_file.name.replace('.stp', '').replace('.step', '').replace('.STP', '').replace('.STEP', '')}_unfolded.stl",
                    mime="application/octet-stream",
                    use_container_width=True
                )
    
    # Display results
    if st.session_state.results:
        results = st.session_state.results
        
        st.markdown("---")
        st.subheader("📊 Calculation Results")
        
        # Results in columns with cards
        rcol1, rcol2, rcol3 = st.columns(3)
        
        with rcol1:
            st.markdown('<p class="result-header">📐 Blank Size (Flat Pattern)</p>', unsafe_allow_html=True)
            st.metric("Length", f"{results['blank_length']:.2f} mm")
            st.metric("Width", f"{results['blank_width']:.2f} mm")
            st.metric("Area", f"{results['blank_area']:.2f} mm²")
        
        with rcol2:
            st.markdown('<p class="result-header">🟫 Metal Size (With Margin)</p>', unsafe_allow_html=True)
            st.metric("Length", f"{results['metal_length']:.2f} mm")
            st.metric("Width", f"{results['metal_width']:.2f} mm")
            st.metric("Area", f"{results['metal_area']:.2f} mm²")
        
        with rcol3:
            st.markdown('<p class="result-header">♻️ Scrap Calculation</p>', unsafe_allow_html=True)
            st.metric("Scrap Area", f"{results['scrap_area']:.2f} mm²")
            scrap_delta = f"{results['scrap_percentage']:.1f}%"
            st.metric("Scrap %", scrap_delta)
            st.metric("Bend Count", f"{results['bend_count']}")
        
        # Visual indicator for scrap
        st.markdown("---")
        scrap_col1, scrap_col2 = st.columns([3, 1])
        with scrap_col1:
            # Ensure scrap percentage is between 0 and 100 for progress bar
            scrap_pct_normalized = max(0.0, min(results['scrap_percentage'] / 100, 1.0))
            st.progress(scrap_pct_normalized, 
                       text=f"Scrap Ratio: {results['scrap_percentage']:.1f}%")
        with scrap_col2:
            if results['scrap_percentage'] < 10:
                st.success("✅ Excellent")
            elif results['scrap_percentage'] < 25:
                st.info("ℹ️ Good")
            elif results['scrap_percentage'] < 40:
                st.warning("⚠️ Moderate")
            else:
                st.error("❌ High Scrap")
        
        # Additional info
        st.markdown("---")
        st.subheader("📋 Additional Information")
        
        info_col1, info_col2 = st.columns(2)
        
        with info_col1:
            st.markdown("**Original 3D Part:**")
            st.write(f"- Volume: {results['original_volume']:.2f} mm³")
            st.write(f"- Surface Area: {results['original_area']:.2f} mm²")
            st.write(f"- Base Face: {results['base_face']} ({results['base_face_area']:.2f} mm²)")
            
            # Calculate weight for common materials
            steel_density = 7.85  # g/cm³
            aluminum_density = 2.70  # g/cm³
            ss_density = 8.00  # g/cm³
            
            st.write(f"- Est. Weight (Steel): {(results['original_volume'] * steel_density / 1000):.2f} g")
            st.write(f"- Est. Weight (Aluminum): {(results['original_volume'] * aluminum_density / 1000):.2f} g")
        
        with info_col2:
            st.markdown("**Unfolded Part:**")
            st.write(f"- Flat Area: {results['unfolded_area']:.2f} mm²")
            st.write(f"- Thickness Used: {results['thickness']} mm")
            st.write(f"- K-Factor Used: {results['k_factor']}")
            st.write(f"- Margin Used: {margin} mm")
            st.write(f"- Bend Count: {results['bend_count']}")
        
        # Export option
        st.markdown("---")
        st.subheader("💾 Export Results")
        
        export_col1, export_col2 = st.columns(2)
        
        with export_col1:
            export_data = {
                "input": {
                    "filename": results['filename'],
                    "thickness_mm": results['thickness'],
                    "k_factor": results['k_factor'],
                    "k_factor_standard": k_factor_standard,
                    "margin_mm": margin
                },
                "output": {
                    "blank_size": {
                        "length_mm": round(results['blank_length'], 2),
                        "width_mm": round(results['blank_width'], 2),
                        "area_mm2": round(results['blank_area'], 2)
                    },
                    "metal_size": {
                        "length_mm": round(results['metal_length'], 2),
                        "width_mm": round(results['metal_width'], 2),
                        "area_mm2": round(results['metal_area'], 2)
                    },
                    "scrap": {
                        "area_mm2": round(results['scrap_area'], 2),
                        "percentage": round(results['scrap_percentage'], 2)
                    },
                    "part_info": {
                        "original_volume_mm3": round(results['original_volume'], 2),
                        "original_area_mm2": round(results['original_area'], 2),
                        "bend_count": results['bend_count'],
                        "base_face": results['base_face']
                    }
                }
            }
            
            json_str = json.dumps(export_data, indent=2)
            base_name = results['filename'].replace('.stp', '').replace('.step', '').replace('.STP', '').replace('.STEP', '')
            
            st.download_button(
                label="📥 Download JSON",
                data=json_str,
                file_name=f"unfold_results_{base_name}.json",
                mime="application/json",
                use_container_width=True
            )
        
        with export_col2:
            # CSV export
            csv_data = f"""Parameter,Value,Unit
Filename,{results['filename']},
Thickness,{results['thickness']},mm
K-Factor,{results['k_factor']},
Margin,{margin},mm
Blank Length,{results['blank_length']:.2f},mm
Blank Width,{results['blank_width']:.2f},mm
Blank Area,{results['blank_area']:.2f},mm²
Metal Length,{results['metal_length']:.2f},mm
Metal Width,{results['metal_width']:.2f},mm
Metal Area,{results['metal_area']:.2f},mm²
Scrap Area,{results['scrap_area']:.2f},mm²
Scrap %,{results['scrap_percentage']:.2f},%
Bend Count,{results['bend_count']},
"""
            st.download_button(
                label="📥 Download CSV",
                data=csv_data,
                file_name=f"unfold_results_{base_name}.csv",
                mime="text/csv",
                use_container_width=True
            )

else:
    # Show instructions when no file is uploaded
    st.info("👆 Please upload a STEP file to begin.")
    
    st.markdown("""
    ### 📖 Instructions
    
    1. **Upload** your 3D sheet metal part as a STEP (.stp/.step) file
    2. **Set Parameters** in the sidebar:
       - Sheet thickness (mm)
       - K-factor for bend allowance (1.0 = outer surface)
       - Material margin for cutting
       - K-factor standard (ANSI or DIN)
       - **Viewer Mode**: Choose between Matplotlib (inline preview) or STL Export
    3. Click **"Unfold & Calculate"** to process
    4. **View 3D** - See both original and unfolded shapes
    5. **View Results** and **Export** if needed
    
    ### 📝 Notes
    - The app automatically detects the largest flat face as the base for unfolding
    - K-factor = 1.0 means bend line at outer surface (common for air bending)
    - Scrap is calculated as: `Metal Area - Unfolded Part Area`
    - **Matplotlib mode**: Shows inline 3D preview (faster, lower quality)
    - **STL Export mode**: Downloads STL files for use in external viewers
    - Results can be exported as JSON or CSV
    
    ### 🔧 Requirements
    - FreeCAD must be installed at `/Applications/FreeCAD.app`
    - SheetMetal workbench must be installed via FreeCAD's Addon Manager
    """)

# Footer
st.markdown("---")
footer_col1, footer_col2, footer_col3 = st.columns([1, 2, 1])
with footer_col2:
    st.caption("🔧 Powered by FreeCAD SheetMetal Workbench | Built with Streamlit")
