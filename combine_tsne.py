import matplotlib.pyplot as plt
import matplotlib.image as mpimg
import os

files = [
    (r"d:\Research\MBG-DTI\KIBA\MBG-DTI\tsne_visualization_ensemble.png", "(a) KIBA"),
    (r"d:\Research\MBG-DTI\Davis\MBG-DTI\tsne_visualization_ensemble.png", "(b) Davis"),
    (r"d:\Research\MBG-DTI\Enzyme\MBG-DTI\tsne_visualization_ensemble.png", "(c) Enzyme"),
    (r"d:\Research\MBG-DTI\ion_channel\MBG-DTI\tsne_visualization_ensemble.png", "(d) Ion Channel"),
    (r"d:\Research\MBG-DTI\GPCRs\MBG-DTI\tsne_visualization_ensemble.png", "(e) GPCRs")
]

# 2x3 grid
fig, axes = plt.subplots(2, 3, figsize=(18, 12))
axes = axes.flatten()

# We will remove axes[5] completely
axes[5].remove()

# Move the bottom row to the center
# Calculate offsets or simply let it be standard grid
# For a standard grid:
for i in range(5):
    ax = axes[i]
    file, label = files[i]
    if os.path.exists(file):
        img = mpimg.imread(file)
        ax.imshow(img)
        ax.set_title(label, fontsize=20, fontweight='bold', pad=15)
    else:
        print(f"File not found: {file}")
    ax.axis('off')

plt.tight_layout()

# Adjust the positions of D and E to center them in the bottom row
# Get positions of D, E
pos_a = axes[0].get_position()
pos_b = axes[1].get_position()
pos_c = axes[2].get_position()
pos_d = axes[3].get_position()
pos_e = axes[4].get_position()

# Width of an axes
width = pos_a.width

# We want D and E to be centered
# The total width used by A,B,C is centered. D should be below A/B, E below B/C
# Let's shift D right by half a column, and E right by half a column
shift = (pos_b.x0 - pos_a.x0) / 2
axes[3].set_position([pos_d.x0 + shift, pos_d.y0, pos_d.width, pos_d.height])
axes[4].set_position([pos_e.x0 + shift, pos_e.y0, pos_e.width, pos_e.height])


plt.savefig(r"d:\Research\MBG-DTI\combined_tsne.png", dpi=300, bbox_inches='tight', pad_inches=0.1)
print("Saved successfully to d:\\Research\\MBG-DTI\\combined_tsne.png")

# Also save a 1x5 version just in case
fig2, axes2 = plt.subplots(1, 5, figsize=(30, 6))
for i in range(5):
    file, label = files[i]
    ax = axes2[i]
    if os.path.exists(file):
        img = mpimg.imread(file)
        ax.imshow(img)
        ax.set_title(label, fontsize=20, fontweight='bold', pad=10)
    ax.axis('off')
plt.tight_layout()
plt.savefig(r"d:\Research\MBG-DTI\combined_tsne_1x5.png", dpi=300, bbox_inches='tight', pad_inches=0.1)
print("Saved 1x5 version successfully to d:\\Research\\MBG-DTI\\combined_tsne_1x5.png")

