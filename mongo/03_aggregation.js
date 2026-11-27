// =====================================================================
// 03_aggregation.js   Run: mongosh medicore mongo/03_aggregation.js
// =====================================================================
db = db.getSiblingDB("medicore");

// Report count and average numeric result per department and month
print("Reports and average result by department & month:");
db.lab_reports.aggregate([
  { $group: {
      _id: {
        department: "$department",
        month: { $dateToString: { format: "%Y-%m", date: "$test_date" } }
      },
      report_count: { $sum: 1 },
      avg_result:   { $avg: "$numeric_result" }
  }},
  { $sort: { "_id.department": 1, "_id.month": 1 } }
]).forEach(printjson);

// Bonus: number of reports per test type
print("\nReports per test type:");
db.lab_reports.aggregate([
  { $group: { _id: "$test_name", reports: { $sum: 1 } } },
  { $sort: { reports: -1 } }
]).forEach(printjson);
