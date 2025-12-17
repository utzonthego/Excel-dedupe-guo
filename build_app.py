import PyInstaller.__main__
import os
import streamlit
import shutil
from PyInstaller.utils.hooks import copy_metadata

# Get streamlit location to include its static assets
streamlit_path = os.path.dirname(streamlit.__file__)

# Helper to format copy_metadata output for command line
def format_metadata(package_name):
    datas = copy_metadata(package_name)
    args = []
    for src, dest in datas:
        args.append(f'--add-data={src}:{dest}')
    return args

# Define the build command
# We use run_desktop.py as the entry point
# We include app.py and utils.py as data files so they are available at runtime
# We verify streamlit's static files are included
cmd = [
    'run_desktop.py',
    '--name=ExcelDeduplicator',
    '--onefile', # Single executable file (easier to share)
    '--clean',
    # Include the source files
    '--add-data=app.py:.',
    '--add-data=utils.py:.',
    # Include Streamlit's internal config/static files
    f'--add-data={streamlit_path}/static:streamlit/static',
    f'--add-data={streamlit_path}/runtime:streamlit/runtime',
    # Dependencies that might be missed
    '--hidden-import=streamlit',
    '--hidden-import=pandas',
    '--hidden-import=openpyxl',
    '--hidden-import=xlsxwriter',
] + format_metadata('streamlit')

print("Running PyInstaller with arguments:")
print(cmd)

PyInstaller.__main__.run(cmd)

print("\nBuild Complete!")
print("Check the 'dist' folder for the executable.")
