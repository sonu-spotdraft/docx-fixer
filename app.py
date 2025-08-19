import streamlit as st
import os
import zipfile
import tempfile
import re
import io
from datetime import datetime

st.set_page_config(
    page_title="DOCX Error Fixer",
    page_icon="🔧",
    layout="centered"
)

def fix_header_file(content):
    """Fix problematic JSON strings in header XML files that cause Angular parsing errors."""
    descr_pattern = r'descr="\{&quot;HashCode&quot;:[^}]*\}"'
    alt_pattern = r'alt="\{&quot;HashCode&quot;:[^}]*\}"'
    
    fixed_content = re.sub(descr_pattern, 'descr=""', content)
    fixed_content = re.sub(alt_pattern, 'alt=""', fixed_content)
    
    return fixed_content

def process_docx_file(uploaded_file):
    """Process a single DOCX file to fix Angular parsing errors."""
    try:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_input_path = os.path.join(temp_dir, "input.docx")
            with open(temp_input_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            
            with zipfile.ZipFile(temp_input_path, 'r') as zip_ref:
                zip_ref.extractall(temp_dir)
            
            word_dir = os.path.join(temp_dir, 'word')
            if not os.path.exists(word_dir):
                return None, "Invalid DOCX file"
            
            # Discover all header files dynamically
            header_files = []
            for file in os.listdir(word_dir):
                if file.startswith('header') and file.endswith('.xml'):
                    header_files.append(file)
            
            files_modified = False
            modified_files = []
            
            for header_file in header_files:
                header_path = os.path.join(word_dir, header_file)
                if os.path.exists(header_path):
                    with open(header_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    fixed_content = fix_header_file(content)
                    
                    if fixed_content != content:
                        with open(header_path, 'w', encoding='utf-8') as f:
                            f.write(fixed_content)
                        files_modified = True
                        modified_files.append(header_file)
            
            if not files_modified:
                return None, "No issues found"
            
            output_buffer = io.BytesIO()
            with zipfile.ZipFile(output_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_ref:
                for root, dirs, files in os.walk(temp_dir):
                    for file in files:
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, temp_dir)
                        zip_ref.write(file_path, arcname)
            
            output_buffer.seek(0)
            return output_buffer, modified_files
            
    except Exception as e:
        return None, f"Error: {str(e)}"

def main():
    st.title("DOCX Error Fixer")
    st.markdown("Fix Angular parsing errors in DOCX files")
    
    uploaded_file = st.file_uploader("Upload DOCX file", type=['docx'])
    
    if uploaded_file:
        if st.button("Fix File", type="primary"):
            with st.spinner("Processing..."):
                result, message = process_docx_file(uploaded_file)
                
                if result:
                    st.success("Fixed successfully!")
                    
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = uploaded_file.name.replace('.docx', f'_fixed_{timestamp}.docx')
                    
                    st.download_button(
                        "Download Fixed File",
                        data=result.getvalue(),
                        file_name=filename,
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                    )
                else:
                    st.error(message)
    
    st.markdown("---")
    st.markdown("*Files are processed securely and deleted immediately*")

if __name__ == "__main__":
    main()
