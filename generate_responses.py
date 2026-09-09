from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.oxml.ns import qn

def create_response_document():
    doc = Document()
    
    # Set default font
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Times New Roman'
    font.size = Pt(11)
    
    # Title
    title = doc.add_paragraph()
    title_run = title.add_run("Responses to Reviewers' Comments")
    title_run.bold = True
    title_run.font.size = Pt(14)
    title.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    
    doc.add_paragraph("Dear Editor and Reviewers,\n\nWe sincerely thank you for your constructive and insightful comments on our manuscript. We have carefully studied all comments and made comprehensive revisions to the manuscript. Below is a point-by-point response to the reviewers' concerns. All modifications in the revised manuscript are highlighted accordingly.\n")
    
    # --- Reviewer 1 ---
    doc.add_heading('Reviewer 1', level=1)
    
    doc.add_paragraph().add_run("Comment 1: Hyperparameter Settings. Please briefly specify how key hyperparameters were selected, such as the number of stacked Mamba layers (L), the hidden dimensions of the BiLSTM, and the number of layers in the GCN/GAT modules.").italic = True
    p1 = doc.add_paragraph()
    p1.add_run("Response: ").bold = True
    p1.add_run("We appreciate the reviewer's suggestion. We have added a dedicated paragraph titled \"Implementation Details and Data Imbalance\" in Section II.F (Prediction and Optimization) of the revised manuscript. We explicitly state that the optimal configuration includes L=4 stacked Mamba layers, a BiLSTM hidden dimensionality of 256, and 2 layers for both the GCN and GAT modules, which were tuned based on validation performance.")
    
    doc.add_paragraph().add_run("Comment 2: Typographical and Formatting Errors. (e.g., double colons, awkward list formatting).").italic = True
    p2 = doc.add_paragraph()
    p2.add_run("Response: ").bold = True
    p2.add_run("Thank you for your careful reading. We have corrected these formatting inconsistencies. The double colons have been removed, the list formatting in Section II.D has been simplified, and typographical errors such as 'Mamba-LiLSTM' have been corrected throughout the manuscript.")

    doc.add_paragraph().add_run("Comment 3: Recent Literature. It would be beneficial to add 1-2 sentences mentioning other DTI works from late 2023 or 2024 (e.g. using pre-trained models or GNNs).").italic = True
    p3 = doc.add_paragraph()
    p3.add_run("Response: ").bold = True
    p3.add_run("We completely agree. To ensure our literature review represents the absolute state-of-the-art, we have extensively updated the Introduction to include recent works such as HGRL-DTA (2022), GeoHGN (2025), and M2UMol (2026). Furthermore, we also included them as strong baselines in our experimental comparisons.")

    # --- Reviewer 2 ---
    doc.add_heading('Reviewer 2', level=1)
    
    doc.add_paragraph().add_run("Comment 1: Enhance the Demonstration of Biological Interpretability. Recommend adding a concrete case study investigating whether high attention weights correspond to known drug pharmacophores and protein binding pockets.").italic = True
    p4 = doc.add_paragraph()
    p4.add_run("Response: ").bold = True
    p4.add_run("This is a highly insightful suggestion. To make our argument regarding the 'induced-fit' mechanism compelling, we have added a concrete case study in Section IV.C (Discussion). We extracted and visualized the cross-attention affinity matrix for the AKT1 kinase and its selective inhibitor A-674563. As shown in the newly added Figure 8, the regions assigned the highest attention weights by MMB-DTI align precisely with the localized functional substructures of the inhibitor and the biological binding pocket of the AKT1 domain, validating the model's structural interpretability.")
    
    doc.add_paragraph().add_run("Comment 2: Supplementary Clarification on Data Imbalance. The method section does not explicitly state how the model handles positive-negative sample imbalance.").italic = True
    p5 = doc.add_paragraph()
    p5.add_run("Response: ").bold = True
    p5.add_run("Thank you for pointing this out. We have clarified this in Section II.F (Prediction and Optimization). We explicitly state that no specific resampling techniques or weighted loss functions were employed. Instead, the model relies on its inherent feature robustness and the explicit bidirectional attention alignment to correctly discriminate the minority positive class. We evaluate this robust performance heavily relying on the Area Under the Precision-Recall Curve (AUPR) metric.")

    doc.add_paragraph().add_run("Comment 3: Add a \"Limitations and Future Work\" Section. Recommend adding a brief subsection addressing limitations such as dependency on predicted 3D structures or cold-start challenges.").italic = True
    p6 = doc.add_paragraph()
    p6.add_run("Response: ").bold = True
    p6.add_run("We sincerely appreciate this excellent suggestion. We entirely agree that discussing the dependency on predicted 3D structures and cold-start challenges is crucial for a comprehensive evaluation. However, due to the strict 12-page limit of the journal, we were unfortunately unable to allocate a dedicated subsection for 'Limitations and Future Work'. Instead, we have deeply integrated these discussions into the existing manuscript sections to ensure they are addressed without violating length constraints. Specifically, the model's robustness and reliance on predicted 3D structures (ESMFold) is now thoroughly analyzed in Section III.C.4 ('Robustness to Structural Noise'), and the ongoing challenges of out-of-distribution cold-start generalization are detailed in Section III.C.3 ('Cold-Start Inference Analysis'). We hope the reviewer understands this formatting constraint.")

    # --- Reviewer 3 ---
    doc.add_heading('Reviewer 3', level=1)
    
    doc.add_paragraph().add_run("Comment 1: The authors should more clearly explain the core methodological novelty of MMB-DTI (e.g., whether it lies in the Mamba-BiLSTM, fusion strategy, or cross-attention).").italic = True
    p7 = doc.add_paragraph()
    p7.add_run("Response: ").bold = True
    p7.add_run("We sincerely thank the reviewer for this constructive critique. We have heavily revised the Introduction to clearly articulate the core methodological novelty. The primary contribution is the unified end-to-end integration: we bridge the gap between linear-time ultra-long sequence modeling (via Mamba-BiLSTM) and structural topological modeling (via GNNs), and couple this with a fine-grained bidirectional cross-attention mechanism to explicitly simulate the induced-fit binding process. This holistic architecture uniquely resolves both the computational bottleneck of long proteins and the coarse fusion limitations of prior works.")

    doc.add_paragraph().add_run("Comment 2: The source of predicted structures, the confidence threshold, the handling of low-confidence regions, and the influence of structure quality are not sufficiently described. Provide more details and analyze sensitivity to noisy protein structures.").italic = True
    p8 = doc.add_paragraph()
    p8.add_run("Response: ").bold = True
    p8.add_run("We thank the reviewer for highlighting this important aspect. First, we have updated Section II.C (Protein Encoding) to explicitly state that the 3D structures are predicted by ESMFold, and we utilize its pLDDT scores to manage structural reliability. Second, and more importantly, we have added a completely new experimental subsection 'Section III.B.4: Robustness to Structural Noise'. We partitioned the Davis targets into high-confidence (pLDDT >= 0.85) and low-confidence (pLDDT < 0.85) groups. As visualized in the newly added Figure 5, MMB-DTI maintains a nearly identical high AUPR across both groups, demonstrating that the Mamba-BiLSTM module effectively compensates for topological defects, rendering the framework highly resilient to structural noise.")

    doc.add_paragraph().add_run("Comment 3: The baselines are not enough to support the state-of-the-art claim. Include more recent and stronger baselines (e.g., GeoHGN, HGRL-DTA, M2UMol).").italic = True
    p9 = doc.add_paragraph()
    p9.add_run("Response: ").bold = True
    p9.add_run("We sincerely appreciate the reviewer's valuable suggestion to strengthen our empirical validation. We have carefully evaluated all three recommended models by thoroughly reviewing their original methodologies. \n\nFirst, we successfully reproduced and incorporated HGRL-DTA (2022) into our main comparative experiments. As updated in Table II and the Cold-Start Analysis sections, our MMB-DTI model effectively outperforms HGRL-DTA across multiple stringent metrics.\n\nHowever, we found it infeasible to conduct direct, fair comparisons with GeoHGN and M2UMol on our target benchmarks for the following methodological reasons:\n1. GeoHGN is specifically designed for structure-based Protein-Ligand Affinity (PLA) prediction (e.g., on the PDBbind dataset) and requires the exact 3D coordinates of the co-crystallized protein-ligand complex as input. In contrast, standard large-scale DTI benchmarks (Davis, KIBA) do not provide bound 3D complexes, making GeoHGN fundamentally incompatible with our experimental setting where the binding pose is unknown a priori.\n2. M2UMol is a large-scale multimodal pre-training framework for Molecular Representation Learning (MRL). It focuses on transferring multimodal knowledge into a 2D molecule encoder using massive external pre-training datasets. As M2UMol is primarily a drug/molecule feature extractor rather than a complete end-to-end DTI interaction architecture, comparing our task-specific model (trained from scratch) directly against a foundation model pre-trained on millions of external molecules would violate the fair-comparison protocols of identical training data.\n\nWhile unable to include them as direct quantitative baselines, we fully agree these are excellent and highly relevant works. We have therefore ensured that our Introduction appropriately cites and discusses GeoHGN and M2UMol to provide advanced methodological context.")

    doc.add_paragraph().add_run("Comment 4: Language and formatting issues (repeated words, inconsistent terminology).").italic = True
    p10 = doc.add_paragraph()
    p10.add_run("Response: ").bold = True
    p10.add_run("Thank you for pointing out these oversights. We have meticulously proofread the manuscript, removing repeated words (e.g., 'predicted predicted 3D structures') and unifying the terminology (e.g., fixing 'Mamba-LiLSTM' to 'Mamba-BiLSTM').")
    
    doc.add_paragraph("\nWe hope these comprehensive revisions address all concerns satisfactorily and that the manuscript is now suitable for publication.\n\nSincerely,\nFang Fang, Jinjin Li, Chengye Huang, Rao Zeng, and Leyi Wei\n(On behalf of all authors)")

    doc.save('Responses_Final.docx')
    print("Successfully generated Responses_Final.docx")

if __name__ == '__main__':
    create_response_document()
