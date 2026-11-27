// =====================================================================
// 01_import_and_indexes.js
// First import the data (run in a normal terminal, NOT inside mongosh):
//   mongoimport --db medicore --collection lab_reports \
//               --jsonArray --drop --file mongo/lab_reports.json
// Then run this file:   mongosh medicore mongo/01_import_and_indexes.js
// =====================================================================
db = db.getSiblingDB("medicore");

print("Documents imported: " + db.lab_reports.countDocuments());

// Index 1: fast retrieval of all reports of one patient
db.lab_reports.createIndex({ patient_id: 1 });

// Index 2: compound index for department/month reporting
db.lab_reports.createIndex({ department: 1, test_date: 1 });

printjson(db.lab_reports.getIndexes());
printjson(db.lab_reports.findOne());
