
// ======================================
// ATTENDIQ - INTERACTIVE DASHBOARD
// ======================================

const demoRows = [
    {name:"Aarav Sharma",id:"STU-2024-081",time:"09:02 AM",status:"Present"},
    {name:"Priya Patel",id:"STU-2024-114",time:"09:04 AM",status:"Present"},
    {name:"Rohan Verma",id:"STU-2023-056",time:"09:11 AM",status:"Late"},
    {name:"Ananya Gupta",id:"STU-2024-209",time:"09:13 AM",status:"Present"},
    {name:"Kabir Singh",id:"STU-2022-037",time:"09:16 AM",status:"Present"},
    {name:"Meera Joshi",id:"STU-2023-162",time:"09:19 AM",status:"Present"},
    {name:"Ishaan Rao",id:"STU-2024-188",time:"09:22 AM",status:"Late"},
    {name:"Diya Nair",id:"STU-2022-091",time:"09:25 AM",status:"Present"}
];

let visibleCount = 5;
let toastTimer;

const $ = id => document.getElementById(id);


// ======================================
// DATE AND TIME
// ======================================

function updateDate() {
    const now = new Date();

    $("todayLabel").textContent =
        now.toLocaleDateString("en-IN", {
            day: "2-digit",
            month: "short",
            year: "numeric"
        });

    $("syncTime").textContent =
        now.toLocaleTimeString("en-IN", {
            hour: "2-digit",
            minute: "2-digit"
        });
}


// ======================================
// TOAST MESSAGE
// ======================================

function showToast(message) {
    $("toast").textContent = "✓ " + message;

    $("toast").classList.add("show");

    clearTimeout(toastTimer);

    toastTimer = setTimeout(() => {
        $("toast").classList.remove("show");
    }, 2500);
}


// ======================================
// MODAL
// ======================================

function openModal(title, message) {
    $("modalTitle").textContent = title;
    $("modalText").textContent = message;

    $("modalBackdrop").classList.add("show");
}

function closeModal() {
    $("modalBackdrop").classList.remove("show");
}

$("modalClose").addEventListener("click", closeModal);
$("modalOk").addEventListener("click", closeModal);

$("modalBackdrop").addEventListener("click", function(event) {
    if (event.target === $("modalBackdrop")) {
        closeModal();
    }
});


// ======================================
// STUDENT TABLE
// ======================================

function renderRows() {

    const search = $("searchInput").value.toLowerCase();
    const filter = $("statusFilter").value;

    const filtered = demoRows.filter(student => {

        const matchesSearch =
            student.name.toLowerCase().includes(search) ||
            student.id.toLowerCase().includes(search);

        const matchesStatus =
            filter === "all" ||
            student.status.toLowerCase() === filter;

        return matchesSearch && matchesStatus;
    });

    const shown = filtered.slice(0, visibleCount);

    $("activityRows").innerHTML = shown.map(student => `
        <tr>
            <td>
                <span class="student-name">${student.name}</span>
            </td>

            <td>${student.id}</td>

            <td>${student.time}</td>

            <td>
                <span class="status-pill ${
                    student.status === "Late"
                    ? "status-late"
                    : "status-present"
                }">
                    ${student.status}
                </span>
            </td>
        </tr>
    `).join("");

    $("recordCount").textContent =
        `Showing ${shown.length} of ${filtered.length} records`;

    $("moreRowsBtn").style.display =
        shown.length < filtered.length ? "block" : "none";
}

$("searchInput").addEventListener("input", function() {
    visibleCount = 5;
    renderRows();
});

$("statusFilter").addEventListener("change", function() {
    visibleCount = 5;
    renderRows();
});

$("moreRowsBtn").addEventListener("click", function() {
    visibleCount = demoRows.length;
    renderRows();
});

$("viewAllBtn").addEventListener("click", function() {
    visibleCount = demoRows.length;
    renderRows();

    showToast("Showing all attendance entries");
});


// ======================================
// ATTENDANCE CHART
// ======================================

function drawChart() {

    const canvas = $("attendanceChart");

    const rect = canvas.getBoundingClientRect();

    const dpr = window.devicePixelRatio || 1;

    canvas.width = rect.width * dpr;
    canvas.height = rect.height * dpr;

    const ctx = canvas.getContext("2d");

    ctx.scale(dpr, dpr);

    const width = rect.width;
    const height = rect.height;

    const padding = {
        left: 32,
        right: 8,
        top: 12,
        bottom: 8
    };

    const present = [78, 86, 82, 92, 88, 95, 87];
    const absent = [22, 14, 18, 8, 12, 5, 13];

    const xPositions = present.map((value, index) =>
        padding.left +
        index * (width - padding.left - padding.right) / 6
    );

    // Chart grid

    ctx.font = "9px Arial";
    ctx.fillStyle = "#9ba5b5";
    ctx.textAlign = "right";

    [0, 25, 50, 75, 100].forEach(value => {

        const y =
            padding.top +
            (height - padding.top - padding.bottom) *
            (1 - value / 100);

        ctx.fillText(value + "%", padding.left - 8, y + 3);

        ctx.strokeStyle =
            document.body.classList.contains("dark")
            ? "#27334a"
            : "#edf0f5";

        ctx.beginPath();
        ctx.moveTo(padding.left, y);
        ctx.lineTo(width - padding.right, y);
        ctx.stroke();
    });

    // Draw chart lines

    function drawLine(values, color) {

        ctx.beginPath();

        values.forEach((value, index) => {

            const y =
                padding.top +
                (height - padding.top - padding.bottom) *
                (1 - value / 100);

            if (index === 0) {
                ctx.moveTo(xPositions[index], y);
            } else {
                ctx.lineTo(xPositions[index], y);
            }
        });

        ctx.strokeStyle = color;
        ctx.lineWidth = 2.5;
        ctx.lineJoin = "round";
        ctx.lineCap = "round";
        ctx.stroke();

        // Draw points

        values.forEach((value, index) => {

            const y =
                padding.top +
                (height - padding.top - padding.bottom) *
                (1 - value / 100);

            ctx.beginPath();

            ctx.arc(xPositions[index], y, 3, 0, Math.PI * 2);

            ctx.fillStyle = color;
            ctx.fill();
        });
    }

    drawLine(present, "#5578f4");
    drawLine(absent, "#f3b35f");
}


// ======================================
// THEME SWITCH
// ======================================

$("themeBtn").addEventListener("click", function() {

    document.body.classList.toggle("dark");

    $("themeBtn").textContent =
        document.body.classList.contains("dark")
        ? "☀"
        : "☾";

    drawChart();

    showToast("Theme changed successfully");
});


// ======================================
// REFRESH DASHBOARD
// ======================================

$("refreshBtn").addEventListener("click", function() {

    updateDate();
    renderRows();
    drawChart();

    showToast("Dashboard refreshed successfully");
});


// ======================================
// EXPORT CSV
// ======================================

$("exportBtn").addEventListener("click", function() {

    const rows = [
        ["Student Name", "Student ID", "Time", "Status"],

        ...demoRows.map(student => [
            student.name,
            student.id,
            student.time,
            student.status
        ])
    ];

    const csv = rows.map(row =>
        row.map(value =>
            `"${String(value).replaceAll('"', '""')}"`
        ).join(",")
    ).join("\n");

    const blob = new Blob(
        [csv],
        {type: "text/csv;charset=utf-8;"}
    );

    const url = URL.createObjectURL(blob);

    const link = document.createElement("a");

    link.href = url;
    link.download = "attendance_report.csv";

    link.click();

    URL.revokeObjectURL(url);

    showToast("CSV report exported successfully");
});


// ======================================
// BUTTON INTERACTIONS
// ======================================

$("periodBtn").addEventListener("click", function() {

    openModal(
        "Date Range",
        "This is currently showing today's sample attendance data. Live date filtering can be connected to your database."
    );
});

$("notificationBtn").addEventListener("click", function() {

    openModal(
        "Notifications",
        "You are all caught up! New attendance alerts will appear here when connected to your backend."
    );
});

$("systemDetailsBtn").addEventListener("click", function() {

    openModal(
        "Recognition System",
        "Sample recognition accuracy: 98.6%. Connect your Python face recognition module to display actual system information."
    );
});

$("helpBtn").addEventListener("click", function() {

    openModal(
        "AttendIQ Help Center",
        "Use the sidebar to navigate. Search students, filter attendance, change themes and export CSV reports."
    );
});


// ======================================
// MOBILE SIDEBAR
// ======================================

$("menuBtn").addEventListener("click", function() {
    $("sidebar").classList.toggle("open");
});

document.querySelectorAll(".nav-link").forEach(link => {

    link.addEventListener("click", function(event) {

        event.preventDefault();

        document.querySelectorAll(".nav-link").forEach(item => {
            item.classList.remove("active");
        });

        link.classList.add("active");

        if (window.innerWidth <= 850) {
            $("sidebar").classList.remove("open");
        }

        const target = document.querySelector(link.getAttribute("href"));

        if (target) {
            target.scrollIntoView({
                behavior: "smooth",
                block: "start"
            });
        }
    });
});


// ======================================
// INITIALIZE DASHBOARD
// ======================================

updateDate();
renderRows();
drawChart();

window.addEventListener("resize", drawChart);
