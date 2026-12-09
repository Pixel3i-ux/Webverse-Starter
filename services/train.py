import os
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from preprocessing import clean_text

training_data = [
    ("fire in the building heavy smoke", "Fire", "Critical"),
    ("warehouse burning flames spreading fast", "Fire", "Critical"),
    ("person injured bleeding badly after fall", "Medical", "Critical"),
    ("heart attack unconscious man needs ambulance", "Medical", "Critical"),
    ("heavy flood water entering houses people trapped", "Flood", "High"),
    ("road completely submerged due to rain", "Flood", "High"),
    ("two cars crashed on main highway", "Accident", "High"),
    ("bike hit a truck traffic blocked", "Accident", "High"),
    ("armed robbery at local store", "Crime", "Medium"),
    ("theft reported wallet and phone stolen", "Crime", "Medium"),
    ("street light broken near park", "Other", "Medium"),
    ("garbage pileup on side road", "Other", "Medium"),
]

texts = [clean_text(item[0]) for item in training_data]
categories = [item[1] for item in training_data]
priorities = [item[2] for item in training_data]

cat_model = make_pipeline(TfidfVectorizer(), LogisticRegression())
cat_model.fit(texts, categories)

prio_model = make_pipeline(TfidfVectorizer(), LogisticRegression())
prio_model.fit(texts, priorities)

os.makedirs("services/models", exist_ok=True)
joblib.dump(cat_model, "services/models/category_model.joblib")
joblib.dump(prio_model, "services/models/priority_model.joblib")

print("Models trained and saved successfully!")