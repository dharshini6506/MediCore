// =====================================================================
// 02_crud.js   - CRUD demo     Run: mongosh medicore mongo/02_crud.js
// =====================================================================
db = db.getSiblingDB("medicore");

// ---- CREATE (insert) ------------------------------------------------
db.lab_reports.insertOne({
  patient_id: 1024,
  department: "Cardiology",
  test_name: "Blood Glucose",
  test_date: new Date("2026-10-12T00:00:00Z"),
  result: "95",
  numeric_result: 95,
  unit: "mg/dL",
  clinical_note: "Routine follow-up",
  tags: ["lab", "follow-up"]
});
print("Inserted demo document for patient 1024");

// ---- READ (find) ----------------------------------------------------
print("\nAll reports of patient 1024:");
db.lab_reports.find({ patient_id: 1024 }).forEach(printjson);

print("\nCardiology glucose reports above 140 mg/dL:");
db.lab_reports.find(
  { department: "Cardiology", test_name: "Blood Glucose", numeric_result: { $gt: 140 } },
  { _id: 0, patient_id: 1, numeric_result: 1, test_date: 1 }
).limit(5).forEach(printjson);

// ---- UPDATE ---------------------------------------------------------
db.lab_reports.updateOne(
  { patient_id: 1024, test_name: "Blood Glucose" },
  { $set: { clinical_note: "Reviewed by doctor - values normal" },
    $addToSet: { tags: "reviewed" } }
);
print("\nAfter update:");
printjson(db.lab_reports.findOne({ patient_id: 1024, test_name: "Blood Glucose" }));

// ---- DELETE ---------------------------------------------------------
const res = db.lab_reports.deleteOne({ patient_id: 1024, test_name: "Blood Glucose" });
print("\nDeleted documents: " + res.deletedCount);
