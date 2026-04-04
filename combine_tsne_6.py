import matplotlib.pyplot as plt
import matplotlib.image as mpimg
import os

files = [
    (r"d:\Research\MBG-DTI\Davis\MBG-DTI\tsne_visualization_ensemble.png", "(a) Davis"),
    (r"d:\Research\MBG-DTI\KIBA\MBG-DTI\tsne_visualization_ensemble.png", "(b) KIBA"),
    (r"d:\Research\MBG-DTI\DrugBank\MBG-DTI\tsne_visualization_ensemble.png", "(c) DrugBank"),
    (r"d:\Research\MBG-DTI\Enzyme\MBG-DTI\tsne_visualization_ensemble.png", "(d) Enzyme"),
    (r"d:\Research\MBG-DTI\ion_channel\MBG-DTI\tsne_visualization_ensemble.png", "(e) Ion Channel"),
    (r"d:\Research\MBG-DTI\GPCRs\MBG-DTI\tsne_visualization_ensemble.png", "(f) GPCRs")
]

fig, axes = plt.subplots(2, 3, figsize=(18, 12))
axes = axes.flatten()

for i in range(6):
    file, label = files[i]
    ax = axes[i]
    if os.path.exists(file):
        img = mpimg.imread(file)
        ax.imshow(img)
        ax.set_title(label, fontsize=20, fontweight='bold', pad=15)
    else:
        print(f"File not found: {file}")
    ax.axis('off')

plt.tight_layout()
plt.savefig(r"d:\Research\MBG-DTI\combined_tsne_6.png", dpi=300, bbox_inches='tight', pad_inches=0.1)
print("Saved successfully to d:\\Research\\MBG-DTI\\combined_tsne_6.png")
