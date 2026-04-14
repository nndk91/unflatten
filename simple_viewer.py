#!/usr/bin/env python3
"""
Simple 3D viewer using matplotlib - fallback option
"""

import streamlit as st
import sys
import os

# FreeCAD paths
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
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from mpl_toolkits.mplot3d.art3d import Poly3DCollection


def shape_to_vertices_faces(shape, quality=0.5):
    """Convert FreeCAD shape to vertices and faces for matplotlib"""
    vertices = []
    faces = []
    vertex_map = {}
    
    for face in shape.Faces:
        try:
            # Triangulate the face
            triangulation = face.tessellate(quality)
            if triangulation:
                points, triangles = triangulation
                
                # Add vertices
                face_indices = []
                for point in points:
                    key = (round(point.x, 4), round(point.y, 4), round(point.z, 4))
                    if key not in vertex_map:
                        vertex_map[key] = len(vertices)
                        vertices.append([point.x, point.y, point.z])
                    face_indices.append(vertex_map[key])
                
                # Add triangles
                for triangle in triangles:
                    if len(triangle) == 3:
                        faces.append([face_indices[i] for i in triangle])
        except:
            pass
    
    return np.array(vertices), faces


def plot_shape_matplotlib(shape, title="3D Shape", color='lightblue', figsize=(8, 6)):
    """Create a matplotlib 3D plot of a shape"""
    fig = plt.figure(figsize=figsize)
    ax = fig.add_subplot(111, projection='3d')
    
    vertices, faces = shape_to_vertices_faces(shape)
    
    if len(vertices) > 0 and len(faces) > 0:
        # Create 3D polygons
        verts = [[vertices[idx] for idx in face] for face in faces]
        poly3d = Poly3DCollection(verts, alpha=0.7, facecolor=color, edgecolor='black', linewidth=0.5)
        ax.add_collection3d(poly3d)
        
        # Set axis limits
        bbox = shape.BoundBox
        max_range = max(bbox.XLength, bbox.YLength, bbox.ZLength) / 2
        
        cx = (bbox.XMax + bbox.XMin) / 2
        cy = (bbox.YMax + bbox.YMin) / 2
        cz = (bbox.ZMax + bbox.ZMin) / 2
        
        ax.set_xlim(cx - max_range, cx + max_range)
        ax.set_ylim(cy - max_range, cy + max_range)
        ax.set_zlim(cz - max_range, cz + max_range)
    
    ax.set_xlabel('X (mm)')
    ax.set_ylabel('Y (mm)')
    ax.set_zlabel('Z (mm)')
    ax.set_title(title)
    
    # Set view angle
    ax.view_init(elev=30, azim=45)
    
    return fig


def display_shapes_streamlit(original_shape, unfolded_shape):
    """Display both shapes in Streamlit using matplotlib"""
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**📦 Original 3D Shape**")
        fig1 = plot_shape_matplotlib(original_shape, "Original 3D", 'lightblue')
        st.pyplot(fig1)
        plt.close(fig1)
    
    with col2:
        st.markdown("**📐 Unfolded Shape (Flat Pattern)**")
        fig2 = plot_shape_matplotlib(unfolded_shape, "Unfolded Flat Pattern", 'lightgreen')
        st.pyplot(fig2)
        plt.close(fig2)


if __name__ == "__main__":
    st.title("Simple 3D Viewer Test")
    
    import tempfile
    
    uploaded_file = st.file_uploader("Upload STEP", type=['stp', 'step'])
    
    if uploaded_file:
        with tempfile.NamedTemporaryFile(delete=False, suffix='.stp') as f:
            f.write(uploaded_file.getvalue())
            temp_path = f.name
        
        try:
            doc = FreeCAD.newDocument("Viewer")
            Part.insert(temp_path, doc.Name)
            
            shape_obj = None
            for obj in doc.Objects:
                if hasattr(obj, 'Shape') and obj.Shape.Solids:
                    shape_obj = obj
                    break
            
            if shape_obj:
                st.write(f"Loaded: {shape_obj.Label}")
                fig = plot_shape_matplotlib(shape_obj.Shape, shape_obj.Label)
                st.pyplot(fig)
            
            FreeCAD.closeDocument(doc.Name)
        finally:
            os.unlink(temp_path)
