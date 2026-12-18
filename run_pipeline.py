import subprocess
import sys

notebooks = [
    "notebooks/step02_Standardized.ipynb",
    "notebooks/step03_Cleaning_CafeLand.ipynb",
    "notebooks/step04_EDA_CafeLand.ipynb",
    "notebooks/step05_Modeling_CafeLand_.ipynb"
]

def run_notebook(path):
    print(f"Running {path}...")
    # Use jupyter nbconvert to execute the notebook in place
    cmd = [sys.executable, "-m", "jupyter", "nbconvert", "--to", "notebook", "--execute", "--inplace", path]
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print(f"Successfully finished {path}")
    except subprocess.CalledProcessError as e:
        print(f"Error running {path}:")
        print(e.stderr)
        sys.exit(1)

if __name__ == "__main__":
    print("Starting pipeline execution...")
    for nb in notebooks:
        run_notebook(nb)
    print("Pipeline execution completed successfully.")

