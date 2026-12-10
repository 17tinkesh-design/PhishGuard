import pandas as pd
import numpy as np
import joblib
import os
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    confusion_matrix,
    classification_report,
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score
)


# ====================================
# 1. LOAD DATA AND SAVED MODEL
# ====================================

df = pd.read_csv("dataset/extracted_features.csv")

bundle = joblib.load("models/best_model.pkl")

model = bundle["model"]
feature_names = bundle["feature_names"]

X = df[feature_names]
y = df["label"]

# Recreate the same test split used in Stage 5
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\n========== MODEL EVALUATION ==========")

# ====================================
# 2. MAKE PREDICTIONS
# ====================================

y_pred = model.predict(X_test)
y_probability = model.predict_proba(X_test)[:, 1]

# ====================================
# 3. EVALUATION METRICS
# ====================================

metrics = {
    "Accuracy": accuracy_score(y_test, y_pred),
    "Precision": precision_score(y_test, y_pred),
    "Recall": recall_score(y_test, y_pred),
    "F1 Score": f1_score(y_test, y_pred),
    "ROC AUC": roc_auc_score(y_test, y_probability)
}

for name, value in metrics.items():
    print(f"{name}: {value:.4f}")

os.makedirs("evaluation", exist_ok=True)

pd.DataFrame(
    list(metrics.items()),
    columns=["Metric", "Score"]
).to_csv("evaluation/metrics.csv", index=False)

# ====================================
# 4. CONFUSION MATRIX HEATMAP
# ====================================

cm = confusion_matrix(y_test, y_pred)

plt.figure(figsize=(7, 5))

sns.heatmap(
    cm,
    annot=True,
    fmt="d",
    cmap="Blues",
    xticklabels=["Legitimate", "Phishing"],
    yticklabels=["Legitimate", "Phishing"]
)

plt.title("Random Forest - Confusion Matrix")
plt.xlabel("Predicted")
plt.ylabel("Actual")

plt.tight_layout()
plt.savefig("evaluation/confusion_matrix.png", dpi=300)
plt.show()

# ====================================
# 5. CLASSIFICATION REPORT
# ====================================

report = classification_report(
    y_test,
    y_pred,
    target_names=["Legitimate", "Phishing"]
)

print("\nClassification Report:")
print(report)

with open("evaluation/classification_report.txt", "w") as file:
    file.write(report)

# ====================================
# 6. FEATURE IMPORTANCE
# ====================================

if hasattr(model, "feature_importances_"):

    importance = pd.DataFrame({
        "Feature": feature_names,
        "Importance": model.feature_importances_
    })

    importance = importance.sort_values(
        by="Importance",
        ascending=False
    )

    print("\nTop 10 Important Features:")
    print(importance.head(10).to_string(index=False))

    importance.to_csv(
        "evaluation/feature_importance.csv",
        index=False
    )

    plt.figure(figsize=(10, 7))

    sns.barplot(
        data=importance.head(10),
        x="Importance",
        y="Feature"
    )

    plt.title("Top 10 URL Feature Importance")
    plt.tight_layout()

    plt.savefig(
        "evaluation/feature_importance.png",
        dpi=300
    )

    plt.show()

else:
    print("Feature importance is not available for this model.")

print("\nEvaluation completed successfully!")