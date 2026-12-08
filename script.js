// FSD-I Integrated Project Script (Shared across Home, Database, and Analysis pages)

// 1. Set dynamic footer year
const yearEl = document.getElementById("year");
if (yearEl) {
  yearEl.textContent = new Date().getFullYear();
}

// 2. Persistent Dark / Light Theme Toggle (Works on all pages)
const themeToggle = document.getElementById("themeToggle");
if (localStorage.getItem("edumetrics_theme") === "dark") {
  document.body.classList.add("dark");
  if (themeToggle) themeToggle.textContent = "☀";
}

if (themeToggle) {
  themeToggle.addEventListener("click", () => {
    document.body.classList.toggle("dark");
    const isDark = document.body.classList.contains("dark");
    themeToggle.textContent = isDark ? "☀" : "☾";
    localStorage.setItem("edumetrics_theme", isDark ? "dark" : "light");
  });
}

// 3. Database Page: Sample Records Array + Live Search & Department Filter
const studentRecords = [
  { id: 1001, name: "Aarav Sharma", dept: "CSE", course: "Database Management Systems", attendance: 95.0, hours: 14.5, total: 94, grade: "O" },
  { id: 1002, name: "Zoya Siddiqui", dept: "AI&ML", course: "Exploratory Data Analysis", attendance: 97.5, hours: 16.0, total: 96, grade: "O" },
  { id: 1003, name: "Kabir Verma", dept: "CSE", course: "Full Stack Development I", attendance: 84.0, hours: 9.5, total: 79, grade: "A" },
  { id: 1004, name: "Rohan Kulkarni", dept: "IT", course: "Exploratory Data Analysis", attendance: 68.0, hours: 4.5, total: 58, grade: "C" },
  { id: 1005, name: "Ananya Joshi", dept: "AI&ML", course: "Full Stack Development I", attendance: 93.0, hours: 13.0, total: 92, grade: "O" },
  { id: 1006, name: "Farhan Shaikh", dept: "IT", course: "Database Management Systems", attendance: 82.5, hours: 8.0, total: 75, grade: "A" },
  { id: 1007, name: "Meera Nair", dept: "AI&ML", course: "Database Management Systems", attendance: 90.0, hours: 12.5, total: 87, grade: "A+" },
  { id: 1008, name: "Karan Deshmukh", dept: "ECE", course: "Database Management Systems", attendance: 62.5, hours: 3.5, total: 54, grade: "C" },
  { id: 1009, name: "Priya Menon", dept: "ECE", course: "Exploratory Data Analysis", attendance: 86.0, hours: 10.0, total: 81, grade: "A+" },
  { id: 1010, name: "Sneha Patil", dept: "CSE", course: "Full Stack Development I", attendance: 71.5, hours: 5.5, total: 64, grade: "B" }
];

const sampleTableBody = document.getElementById("sampleTableBody");
const dbSearchInput = document.getElementById("dbSearchInput");
const deptFilter = document.getElementById("deptFilter");
const recordCount = document.getElementById("recordCount");
const dbEmptyMsg = document.getElementById("dbEmptyMsg");

function renderSampleTable() {
  if (!sampleTableBody) return;

  const query = (dbSearchInput ? dbSearchInput.value : "").trim().toLowerCase();
  const selectedDept = deptFilter ? deptFilter.value : "ALL";

  const filtered = studentRecords.filter((rec) => {
    const matchesDept = selectedDept === "ALL" || rec.dept === selectedDept;
    const matchesText =
      rec.name.toLowerCase().includes(query) ||
      rec.course.toLowerCase().includes(query) ||
      rec.grade.toLowerCase().includes(query) ||
      String(rec.id).includes(query);
    return matchesDept && matchesText;
  });

  sampleTableBody.innerHTML = "";
  filtered.forEach((rec) => {
    const row = document.createElement("tr");
    row.innerHTML = `
      <td>${rec.id}</td>
      <td><strong>${rec.name}</strong></td>
      <td>${rec.dept}</td>
      <td>${rec.course}</td>
      <td>${rec.attendance.toFixed(1)}%</td>
      <td>${rec.hours.toFixed(1)} hrs</td>
      <td><strong>${rec.total}</strong></td>
      <td><span class="badge">${rec.grade}</span></td>
    `;
    sampleTableBody.appendChild(row);
  });

  if (recordCount) {
    recordCount.textContent = `Showing ${filtered.length} of ${studentRecords.length} records`;
  }
  if (dbEmptyMsg) {
    dbEmptyMsg.hidden = filtered.length !== 0;
  }
}

if (sampleTableBody) {
  renderSampleTable();
  if (dbSearchInput) dbSearchInput.addEventListener("input", renderSampleTable);
  if (deptFilter) deptFilter.addEventListener("change", renderSampleTable);
}

// 4. Database Page: Show / Hide Individual & All SQL Query Outputs
const queryToggleBtns = document.querySelectorAll(".toggle-btn[data-target]");
queryToggleBtns.forEach((btn) => {
  btn.addEventListener("click", () => {
    const target = document.getElementById(btn.dataset.target);
    if (!target) return;
    const isHidden = target.hasAttribute("hidden");
    if (isHidden) {
      target.removeAttribute("hidden");
      btn.textContent = "Hide Output";
    } else {
      target.setAttribute("hidden", "");
      btn.textContent = "Show Output";
    }
  });
});

const toggleAllQueriesBtn = document.getElementById("toggleAllQueries");
let allExpanded = true;
if (toggleAllQueriesBtn) {
  toggleAllQueriesBtn.addEventListener("click", () => {
    allExpanded = !allExpanded;
    queryToggleBtns.forEach((btn) => {
      const target = document.getElementById(btn.dataset.target);
      if (!target) return;
      if (allExpanded) {
        target.removeAttribute("hidden");
        btn.textContent = "Hide Output";
      } else {
        target.setAttribute("hidden", "");
        btn.textContent = "Show Output";
      }
    });
  });
}

// 5. Analysis Page: Render 4 Interactive Charts using Chart.js
if (typeof Chart !== "undefined" && document.getElementById("deptChart")) {
  const deptCtx = document.getElementById("deptChart");
  const deptDataMap = {
    score: {
      label: "Average Total Score (/100)",
      values: [78.4, 76.5, 72.8, 70.4]
    },
    attendance: {
      label: "Average Attendance (%)",
      values: [86.5, 85.0, 81.7, 79.4]
    }
  };

  const deptChart = new Chart(deptCtx, {
    type: "bar",
    data: {
      labels: ["AI&ML", "CSE", "IT", "ECE"],
      datasets: [{
        label: deptDataMap.score.label,
        data: deptDataMap.score.values,
        backgroundColor: ["#6558d3", "#8b7ff0", "#4f9cf9", "#36a879"],
        borderRadius: 8
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: { y: { beginAtZero: true, max: 100 } }
    }
  });

  const metricSelect = document.getElementById("chartMetricSelect");
  if (metricSelect) {
    metricSelect.addEventListener("change", () => {
      const chosen = deptDataMap[metricSelect.value];
      deptChart.data.datasets[0].label = chosen.label;
      deptChart.data.datasets[0].data = chosen.values;
      deptChart.update();
    });
  }

  // Chart 2: Attendance Brackets vs Mean Score
  new Chart(document.getElementById("attendanceChart"), {
    type: "line",
    data: {
      labels: ["< 65%", "65–74%", "75–82%", "83–89%", "90–100%"],
      datasets: [{
        label: "Average Exam Score (/100)",
        data: [45.7, 61.8, 69.7, 77.7, 87.3],
        borderColor: "#6558d3",
        backgroundColor: "rgba(101, 88, 211, 0.16)",
        fill: true,
        tension: 0.32,
        pointRadius: 5
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: { y: { beginAtZero: false, min: 40, max: 100 } }
    }
  });

  // Chart 3: Grade Distribution Doughnut
  new Chart(document.getElementById("gradeChart"), {
    type: "doughnut",
    data: {
      labels: ["O (90+)", "A+ (80-89)", "A (70-79)", "B+ (60-69)", "B (50-59)", "C (<50)"],
      datasets: [{
        data: [68, 142, 136, 94, 42, 18],
        backgroundColor: ["#36a879", "#6558d3", "#8b7ff0", "#4f9cf9", "#f59e0b", "#ef4444"]
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false
    }
  });

  // Chart 4: Weekly Study Hours vs Internal & External Marks
  new Chart(document.getElementById("studyChart"), {
    type: "bar",
    data: {
      labels: ["Low (< 6 hrs/wk)", "Moderate (6–11 hrs/wk)", "High (> 11 hrs/wk)"],
      datasets: [
        {
          label: "Avg Internal Marks (/40)",
          data: [25.3, 30.5, 34.9],
          backgroundColor: "#8b7ff0",
          borderRadius: 6
        },
        {
          label: "Avg External Marks (/60)",
          data: [36.1, 44.2, 51.1],
          backgroundColor: "#6558d3",
          borderRadius: 6
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: { y: { beginAtZero: true, max: 65 } }
    }
  });
}
