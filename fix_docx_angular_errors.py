#!/usr/bin/env python3
"""
DOCX Error Fixer

This script fixes Angular expression parsing errors in DOCX files by removing
problematic JSON strings from header files that contain colons which confuse
the Angular parser.

Usage:
    python fix_docx_angular_errors.py <input_directory> [output_directory]
    
Example:
    python fix_docx_angular_errors.py ./docx_files ./fixed_docx_files
"""

import os
import sys
import zipfile
import tempfile
import shutil
import re
from pathlib import Path
import argparse


def fix_header_file(content):
    """
    Fix problematic JSON strings in header XML files that cause Angular parsing errors.
    
    Args:
        content (str): The XML content of a header file
        
    Returns:
        str: The fixed XML content
    """
    # Pattern to match the problematic JSON strings in descr attributes
    descr_pattern = r'descr="\{&quot;HashCode&quot;:[^}]*\}"'
    
    # Pattern to match the problematic JSON strings in alt attributes
    alt_pattern = r'alt="\{&quot;HashCode&quot;:[^}]*\}"'
    
    # Replace with empty attributes
    fixed_content = re.sub(descr_pattern, 'descr=""', content)
    fixed_content = re.sub(alt_pattern, 'alt=""', fixed_content)
    
    return fixed_content


def process_docx_file(input_path, output_path):
    """
    Process a single DOCX file to fix Angular parsing errors.
    
    Args:
        input_path (str): Path to the input DOCX file
        output_path (str): Path where the fixed DOCX file should be saved
        
    Returns:
        bool: True if the file was processed successfully, False otherwise
    """
    try:
        # Create a temporary directory for processing
        with tempfile.TemporaryDirectory() as temp_dir:
            # Extract the DOCX file
            with zipfile.ZipFile(input_path, 'r') as zip_ref:
                zip_ref.extractall(temp_dir)
            
            # Check if word directory exists
            word_dir = os.path.join(temp_dir, 'word')
            if not os.path.exists(word_dir):
                print(f"Warning: No 'word' directory found in {input_path}")
                return False
            
            # Process header files
            header_files = ['header1.xml', 'header2.xml', 'header3.xml', 'header4.xml']
            files_modified = False
            
            for header_file in header_files:
                header_path = os.path.join(word_dir, header_file)
                if os.path.exists(header_path):
                    # Read the header file
                    with open(header_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # Fix the content
                    fixed_content = fix_header_file(content)
                    
                    # Check if any changes were made
                    if fixed_content != content:
                        # Write the fixed content back
                        with open(header_path, 'w', encoding='utf-8') as f:
                            f.write(fixed_content)
                        files_modified = True
                        print(f"  Fixed {header_file}")
            
            # Create the output directory if it doesn't exist
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            # Recreate the DOCX file
            with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zip_ref:
                for root, dirs, files in os.walk(temp_dir):
                    for file in files:
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, temp_dir)
                        zip_ref.write(file_path, arcname)
            
            if files_modified:
                print(f"✓ Fixed: {input_path} -> {output_path}")
            else:
                print(f"- No issues found: {input_path}")
            
            return True
            
    except Exception as e:
        print(f"✗ Error processing {input_path}: {str(e)}")
        return False


def find_docx_files(directory):
    """
    Find all DOCX files in the given directory and subdirectories.
    
    Args:
        directory (str): Directory to search for DOCX files
        
    Returns:
        list: List of paths to DOCX files
    """
    docx_files = []
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.lower().endswith('.docx'):
                docx_files.append(os.path.join(root, file))
    return docx_files


def main():
    """Main function to process DOCX files."""
    parser = argparse.ArgumentParser(
        description='Fix Angular parsing errors in DOCX files by removing problematic JSON strings from headers.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python fix_docx_angular_errors.py ./docx_files
  python fix_docx_angular_errors.py ./docx_files ./fixed_docx_files
  python fix_docx_angular_errors.py ./docx_files --overwrite
        """
    )
    
    parser.add_argument('input_dir', help='Directory containing DOCX files to process')
    parser.add_argument('output_dir', nargs='?', help='Directory to save fixed DOCX files (default: input_dir with "_fixed" suffix)')
    parser.add_argument('--overwrite', action='store_true', help='Overwrite original files instead of creating new ones')
    
    args = parser.parse_args()
    
    # Validate input directory
    if not os.path.exists(args.input_dir):
        print(f"Error: Input directory '{args.input_dir}' does not exist.")
        sys.exit(1)
    
    # Determine output directory
    if args.overwrite:
        output_dir = args.input_dir
    elif args.output_dir:
        output_dir = args.output_dir
    else:
        output_dir = args.input_dir + '_fixed'
    
    # Find all DOCX files
    print(f"Searching for DOCX files in: {args.input_dir}")
    docx_files = find_docx_files(args.input_dir)
    
    if not docx_files:
        print("No DOCX files found in the specified directory.")
        sys.exit(0)
    
    print(f"Found {len(docx_files)} DOCX file(s)")
    print()
    
    # Process each file
    successful = 0
    failed = 0
    
    for docx_file in docx_files:
        print(f"Processing: {docx_file}")
        
        if args.overwrite:
            # Process in place
            success = process_docx_file(docx_file, docx_file)
        else:
            # Create new file in output directory
            rel_path = os.path.relpath(docx_file, args.input_dir)
            output_file = os.path.join(output_dir, rel_path)
            success = process_docx_file(docx_file, output_file)
        
        if success:
            successful += 1
        else:
            failed += 1
        
        print()
    
    # Summary
    print("=" * 50)
    print("SUMMARY")
    print("=" * 50)
    print(f"Total files processed: {len(docx_files)}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    
    if not args.overwrite and successful > 0:
        print(f"\nFixed files saved to: {output_dir}")


if __name__ == "__main__":
    main()
