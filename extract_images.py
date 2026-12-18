import json
import os
import base64

notebooks = [
    "notebooks/step04_EDA_CafeLand.ipynb",
    "notebooks/step05_Modeling_CafeLand_.ipynb"
]

out_dir = "images"
os.makedirs(out_dir, exist_ok=True)

image_mapping = []

for nb_path in notebooks:
    with open(nb_path, "r", encoding="utf-8") as f:
        nb = json.load(f)
    
    nb_name = os.path.basename(nb_path).split('.')[0]
    
    img_idx = 1
    for i, cell in enumerate(nb.get("cells", [])):
        if cell.get("cell_type") == "code":
            for output in cell.get("outputs", []):
                if "data" in output and "image/png" in output["data"]:
                    png_b64 = output["data"]["image/png"]
                    img_filename = f"{nb_name}_fig{img_idx}.png"
                    img_path = os.path.join(out_dir, img_filename)
                    with open(img_path, "wb") as img_file:
                        img_file.write(base64.b64decode(png_b64))
                    
                    print(f"Saved {img_path} from cell {i+1}")
                    image_mapping.append({
                        "notebook": nb_name,
                        "cell_idx": i,
                        "file": img_path
                    })
                    img_idx += 1
