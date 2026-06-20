"""
patch_workbench.py — replaces the SQL Workbench page in app.py
Run: python patch_workbench.py
"""

NEW_SECTION = r'''# PAGE 4 — SQL QUERY WORKBENCH
# ══════════════════════════════════════════════════════════════════
elif page == "🔍  SQL Workbench":
    st.markdown("""
    <div class="hero-header">
        <div class="hero-title">🔍 SQL Query Workbench</div>
        <div class="hero-subtitle">Real SQL — Aggregation · GROUP BY · HAVING · JOIN · CASE WHEN · Subqueries</div>
    </div>
    """, unsafe_allow_html=True)

    # Ensure CSV view is loaded into SQLite for JOIN queries
    try:
        df_students[["StudentID", "Name", "Grade", "Gender", "City"]]\
            .to_sql("students_view", conn, if_exists="replace", index=False)
    except Exception:
        pass

    # ── 15 categorised queries ────────────────────────────────────────
    QUERY_CATEGORIES = {
        "── SELECT A CATEGORY ──": {},

        "📊  Aggregation  (COUNT · SUM · AVG · ROUND)": {
            "1A · Status count + percentage  [COUNT + GROUP BY + Subquery]": {
                "tags": ["COUNT", "GROUP BY", "ROUND", "Subquery"],
                "desc": "Counts records per attendance status and shows what percentage each status represents out of the total.",
                "sql": (
                    "SELECT\n"
                    "    Status,\n"
                    "    COUNT(*)  AS TotalRecords,\n"
                    "    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM attendance_records), 2)  AS Percentage\n"
                    "FROM attendance_records\n"
                    "GROUP BY Status\n"
                    "ORDER BY TotalRecords DESC;"
                ),
            },
            "1B · Per-student absence count  [COUNT + HAVING]": {
                "tags": ["COUNT", "GROUP BY", "HAVING", "ORDER BY"],
                "desc": "Finds students absent more than 2 times. HAVING filters the grouped result — you cannot use WHERE on aggregate functions.",
                "sql": (
                    "SELECT\n"
                    "    StudentID,\n"
                    "    COUNT(*)  AS TotalAbsences\n"
                    "FROM attendance_records\n"
                    "WHERE Status = 'Absent'\n"
                    "GROUP BY StudentID\n"
                    "HAVING TotalAbsences > 2\n"
                    "ORDER BY TotalAbsences DESC;"
                ),
            },
            "1C · Subject-wise breakdown  [SUM + CASE WHEN + ROUND]": {
                "tags": ["SUM", "CASE WHEN", "GROUP BY", "ROUND"],
                "desc": "Aggregates Present, Absent and Late counts per subject using CASE WHEN inside SUM, then computes attendance percentage.",
                "sql": (
                    "SELECT\n"
                    "    SubjectCode,\n"
                    "    COUNT(*)   AS TotalRecords,\n"
                    "    SUM(CASE WHEN Status = 'Present' THEN 1 ELSE 0 END)  AS PresentCount,\n"
                    "    SUM(CASE WHEN Status = 'Absent'  THEN 1 ELSE 0 END)  AS AbsentCount,\n"
                    "    SUM(CASE WHEN Status = 'Late'    THEN 1 ELSE 0 END)  AS LateCount,\n"
                    "    ROUND(\n"
                    "        SUM(CASE WHEN Status = 'Present' THEN 1 ELSE 0 END) * 100.0 / COUNT(*),\n"
                    "    1)  AS AttendancePct\n"
                    "FROM attendance_records\n"
                    "GROUP BY SubjectCode\n"
                    "ORDER BY AttendancePct DESC;"
                ),
            },
            "1D · Teacher workload summary  [COUNT + SUM + GROUP BY]": {
                "tags": ["COUNT", "SUM", "GROUP BY", "ORDER BY"],
                "desc": "Counts total records marked by each teacher and breaks them down by Present vs Absent entries.",
                "sql": (
                    "SELECT\n"
                    "    MarkedBy  AS Teacher,\n"
                    "    COUNT(*)  AS TotalMarked,\n"
                    "    SUM(CASE WHEN Status = 'Present' THEN 1 ELSE 0 END)  AS PresentMarked,\n"
                    "    SUM(CASE WHEN Status = 'Absent'  THEN 1 ELSE 0 END)  AS AbsentMarked\n"
                    "FROM attendance_records\n"
                    "GROUP BY MarkedBy\n"
                    "ORDER BY TotalMarked DESC;"
                ),
            },
        },

        "🔗  JOIN  (SQL table + CSV view combined)": {
            "2A · Student name + class with absences  [JOIN + GROUP BY]": {
                "tags": ["JOIN", "GROUP BY", "COUNT", "ORDER BY"],
                "desc": "Joins the SQL attendance table with the CSV student view to list absentees by real name and class section.",
                "sql": (
                    "SELECT\n"
                    "    ar.StudentID,\n"
                    "    sv.Name,\n"
                    "    sv.Grade,\n"
                    "    sv.Gender,\n"
                    "    COUNT(*)  AS TotalAbsences\n"
                    "FROM attendance_records ar\n"
                    "JOIN students_view sv ON ar.StudentID = sv.StudentID\n"
                    "WHERE ar.Status = 'Absent'\n"
                    "GROUP BY ar.StudentID, sv.Name, sv.Grade, sv.Gender\n"
                    "ORDER BY TotalAbsences DESC\n"
                    "LIMIT 20;"
                ),
            },
            "2B · Class-wise attendance rate  [JOIN + ROUND + CASE WHEN]": {
                "tags": ["JOIN", "GROUP BY", "ROUND", "CASE WHEN"],
                "desc": "Joins both tables to compute the attendance percentage per class section, sorted from best to worst.",
                "sql": (
                    "SELECT\n"
                    "    sv.Grade,\n"
                    "    COUNT(*)  AS TotalRecords,\n"
                    "    SUM(CASE WHEN ar.Status = 'Present' THEN 1 ELSE 0 END)  AS PresentCount,\n"
                    "    ROUND(\n"
                    "        SUM(CASE WHEN ar.Status = 'Present' THEN 1 ELSE 0 END) * 100.0 / COUNT(*),\n"
                    "    2)  AS AttendanceRate\n"
                    "FROM attendance_records ar\n"
                    "JOIN students_view sv ON ar.StudentID = sv.StudentID\n"
                    "GROUP BY sv.Grade\n"
                    "ORDER BY AttendanceRate DESC;"
                ),
            },
            "2C · Gender-wise absence comparison  [JOIN + GROUP BY]": {
                "tags": ["JOIN", "GROUP BY", "COUNT", "ROUND"],
                "desc": "Compares absence counts and rates between Male and Female students using a JOIN with the CSV demographics.",
                "sql": (
                    "SELECT\n"
                    "    sv.Gender,\n"
                    "    COUNT(*)  AS TotalRecords,\n"
                    "    SUM(CASE WHEN ar.Status = 'Absent' THEN 1 ELSE 0 END)  AS AbsenceCount,\n"
                    "    ROUND(\n"
                    "        SUM(CASE WHEN ar.Status = 'Absent' THEN 1 ELSE 0 END) * 100.0 / COUNT(*),\n"
                    "    2)  AS AbsenceRatePct\n"
                    "FROM attendance_records ar\n"
                    "JOIN students_view sv ON ar.StudentID = sv.StudentID\n"
                    "GROUP BY sv.Gender\n"
                    "ORDER BY AbsenceRatePct DESC;"
                ),
            },
            "2D · City-wise absenteeism  [JOIN + HAVING]": {
                "tags": ["JOIN", "GROUP BY", "HAVING", "ORDER BY"],
                "desc": "Finds cities with more than 5 total absences by joining student city info from the CSV view.",
                "sql": (
                    "SELECT\n"
                    "    sv.City,\n"
                    "    COUNT(*)  AS AbsenceCount\n"
                    "FROM attendance_records ar\n"
                    "JOIN students_view sv ON ar.StudentID = sv.StudentID\n"
                    "WHERE ar.Status = 'Absent'\n"
                    "GROUP BY sv.City\n"
                    "HAVING AbsenceCount > 5\n"
                    "ORDER BY AbsenceCount DESC;"
                ),
            },
        },

        "🔍  Filtering & Sorting  (WHERE · HAVING · ORDER BY)": {
            "3A · Chronically absent students  [GROUP BY + HAVING]": {
                "tags": ["GROUP BY", "HAVING", "ORDER BY"],
                "desc": "Classic HAVING clause: lists students absent more than 3 times. Note HAVING works on aggregated groups, WHERE does not.",
                "sql": (
                    "SELECT\n"
                    "    StudentID,\n"
                    "    COUNT(*)  AS AbsenceCount\n"
                    "FROM attendance_records\n"
                    "WHERE Status = 'Absent'\n"
                    "GROUP BY StudentID\n"
                    "HAVING AbsenceCount > 3\n"
                    "ORDER BY AbsenceCount DESC;"
                ),
            },
            "3B · Late arrivals with reason  [WHERE + ORDER BY + LIMIT]": {
                "tags": ["WHERE", "ORDER BY", "LIMIT"],
                "desc": "Retrieves all Late status records with their reason field, sorted by most recent date first.",
                "sql": (
                    "SELECT\n"
                    "    StudentID,\n"
                    "    Date,\n"
                    "    SubjectCode,\n"
                    "    Reason,\n"
                    "    MarkedBy\n"
                    "FROM attendance_records\n"
                    "WHERE Status = 'Late'\n"
                    "ORDER BY Date DESC\n"
                    "LIMIT 30;"
                ),
            },
            "3C · Absence reasons breakdown  [GROUP BY + COUNT + WHERE]": {
                "tags": ["GROUP BY", "COUNT", "WHERE", "ORDER BY"],
                "desc": "Shows which absence reasons occur most frequently, excluding the default 'N/A' placeholder.",
                "sql": (
                    "SELECT\n"
                    "    Reason,\n"
                    "    COUNT(*)  AS Frequency\n"
                    "FROM attendance_records\n"
                    "WHERE Status = 'Absent'\n"
                    "  AND Reason != 'N/A'\n"
                    "GROUP BY Reason\n"
                    "ORDER BY Frequency DESC;"
                ),
            },
            "3D · Daily summary by date  [GROUP BY Date + SUM + CASE WHEN]": {
                "tags": ["GROUP BY", "SUM", "CASE WHEN", "ORDER BY"],
                "desc": "Summarises Present, Absent and Late counts per school date using conditional aggregation.",
                "sql": (
                    "SELECT\n"
                    "    Date,\n"
                    "    SUM(CASE WHEN Status = 'Present' THEN 1 ELSE 0 END)  AS Present,\n"
                    "    SUM(CASE WHEN Status = 'Absent'  THEN 1 ELSE 0 END)  AS Absent,\n"
                    "    SUM(CASE WHEN Status = 'Late'    THEN 1 ELSE 0 END)  AS Late,\n"
                    "    COUNT(*)  AS Total\n"
                    "FROM attendance_records\n"
                    "GROUP BY Date\n"
                    "ORDER BY Date DESC\n"
                    "LIMIT 30;"
                ),
            },
        },

        "🧩  Subqueries & Advanced  (CASE WHEN · Nested SELECT)": {
            "4A · Students below average attendance  [Subquery + HAVING]": {
                "tags": ["SUBQUERY", "GROUP BY", "HAVING", "AVG"],
                "desc": "Uses a nested subquery to compute the overall average attendance, then lists all students who fall below it.",
                "sql": (
                    "SELECT\n"
                    "    StudentID,\n"
                    "    ROUND(\n"
                    "        SUM(CASE WHEN Status = 'Present' THEN 1 ELSE 0 END) * 100.0 / COUNT(*),\n"
                    "    2)  AS AttendancePct\n"
                    "FROM attendance_records\n"
                    "GROUP BY StudentID\n"
                    "HAVING AttendancePct < (\n"
                    "    SELECT ROUND(\n"
                    "        SUM(CASE WHEN Status = 'Present' THEN 1 ELSE 0 END) * 100.0 / COUNT(*),\n"
                    "    2)\n"
                    "    FROM attendance_records\n"
                    ")\n"
                    "ORDER BY AttendancePct ASC\n"
                    "LIMIT 20;"
                ),
            },
            "4B · Risk classification  [CASE WHEN + GROUP BY + ROUND]": {
                "tags": ["CASE WHEN", "GROUP BY", "ROUND", "LABEL"],
                "desc": "Labels each student as 'Critical' (<60%), 'At Risk' (<75%), or 'Safe' (>=75%) based on computed attendance rate.",
                "sql": (
                    "SELECT\n"
                    "    StudentID,\n"
                    "    ROUND(\n"
                    "        SUM(CASE WHEN Status = 'Present' THEN 1 ELSE 0 END) * 100.0 / COUNT(*),\n"
                    "    1)  AS AttendancePct,\n"
                    "    CASE\n"
                    "        WHEN SUM(CASE WHEN Status = 'Present' THEN 1 ELSE 0 END) * 100.0 / COUNT(*) < 60\n"
                    "            THEN 'Critical'\n"
                    "        WHEN SUM(CASE WHEN Status = 'Present' THEN 1 ELSE 0 END) * 100.0 / COUNT(*) < 75\n"
                    "            THEN 'At Risk'\n"
                    "        ELSE 'Safe'\n"
                    "    END  AS RiskLevel\n"
                    "FROM attendance_records\n"
                    "GROUP BY StudentID\n"
                    "ORDER BY AttendancePct ASC;"
                ),
            },
            "4C · Subject with highest absence rate  [Derived Subquery]": {
                "tags": ["SUBQUERY", "ROUND", "ORDER BY", "LIMIT"],
                "desc": "Nests a GROUP BY query as a derived table to rank subjects by absenteeism rate and return only the top result.",
                "sql": (
                    "SELECT SubjectCode, AbsenceCount, TotalCount,\n"
                    "    ROUND(AbsenceCount * 100.0 / TotalCount, 2)  AS AbsenceRatePct\n"
                    "FROM (\n"
                    "    SELECT\n"
                    "        SubjectCode,\n"
                    "        SUM(CASE WHEN Status = 'Absent' THEN 1 ELSE 0 END)  AS AbsenceCount,\n"
                    "        COUNT(*)  AS TotalCount\n"
                    "    FROM attendance_records\n"
                    "    GROUP BY SubjectCode\n"
                    ") sub\n"
                    "ORDER BY AbsenceRatePct DESC\n"
                    "LIMIT 1;"
                ),
            },
            "4D · Full student report  [JOIN + CASE WHEN + ROUND + GROUP BY]": {
                "tags": ["JOIN", "CASE WHEN", "ROUND", "GROUP BY"],
                "desc": "Complete per-student academic report joining name/class from CSV with attendance stats and risk classification.",
                "sql": (
                    "SELECT\n"
                    "    ar.StudentID,\n"
                    "    sv.Name,\n"
                    "    sv.Grade,\n"
                    "    sv.Gender,\n"
                    "    COUNT(*)  AS TotalDays,\n"
                    "    SUM(CASE WHEN ar.Status = 'Present' THEN 1 ELSE 0 END)  AS Present,\n"
                    "    SUM(CASE WHEN ar.Status = 'Absent'  THEN 1 ELSE 0 END)  AS Absent,\n"
                    "    SUM(CASE WHEN ar.Status = 'Late'    THEN 1 ELSE 0 END)  AS Late,\n"
                    "    ROUND(\n"
                    "        SUM(CASE WHEN ar.Status = 'Present' THEN 1 ELSE 0 END) * 100.0 / COUNT(*),\n"
                    "    1)  AS AttendancePct,\n"
                    "    CASE\n"
                    "        WHEN SUM(CASE WHEN ar.Status = 'Present' THEN 1 ELSE 0 END)\n"
                    "             * 100.0 / COUNT(*) < 60  THEN 'Critical'\n"
                    "        WHEN SUM(CASE WHEN ar.Status = 'Present' THEN 1 ELSE 0 END)\n"
                    "             * 100.0 / COUNT(*) < 75  THEN 'At Risk'\n"
                    "        ELSE 'Safe'\n"
                    "    END  AS RiskLevel\n"
                    "FROM attendance_records ar\n"
                    "JOIN students_view sv ON ar.StudentID = sv.StudentID\n"
                    "GROUP BY ar.StudentID, sv.Name, sv.Grade, sv.Gender\n"
                    "ORDER BY AttendancePct ASC;"
                ),
            },
        },
    }

    # Flatten for selectbox
    flat_options, query_map = [], {}
    for cat, queries in QUERY_CATEGORIES.items():
        if not queries:
            flat_options.append(cat)
        else:
            for name, meta in queries.items():
                flat_options.append(name)
                query_map[name] = meta

    cq1, cq2 = st.columns([3, 1])
    with cq1:
        selected_preset = st.selectbox("📋 Choose a Preset Query", flat_options)
    with cq2:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("""<div style="background:rgba(99,102,241,0.12);border:1px solid
        rgba(99,102,241,0.3);border-radius:10px;padding:10px 14px;font-size:0.8rem;
        color:#c7d2fe;">💡 Pick a preset or write custom SQL</div>""", unsafe_allow_html=True)

    # Show description & SQL concept tags
    selected_meta = query_map.get(selected_preset)
    if selected_meta:
        tag_html = "".join([
            f'<span style="background:rgba(99,102,241,0.2);color:#a5b4fc;'
            f'border:1px solid rgba(99,102,241,0.35);border-radius:20px;'
            f'padding:3px 10px;font-size:0.75rem;font-weight:600;margin-right:6px;">{t}</span>'
            for t in selected_meta["tags"]
        ])
        st.markdown(
            f'<div style="background:rgba(30,41,59,0.6);border:1px solid rgba(99,102,241,0.2);'
            f'border-left:4px solid #6366f1;border-radius:10px;padding:14px 18px;margin:10px 0;">'
            f'<div style="margin-bottom:8px;">{tag_html}</div>'
            f'<div style="color:#cbd5e1;font-size:0.88rem;">📝 {selected_meta["desc"]}</div>'
            f'</div>',
            unsafe_allow_html=True
        )
        default_sql = selected_meta["sql"]
    else:
        default_sql = ""

    user_sql = st.text_area("✍️ SQL Editor — edit or write your own",
                            value=default_sql, height=230,
                            placeholder="SELECT * FROM attendance_records LIMIT 10;")

    c_run, c_exp, _ = st.columns([1, 1, 4])
    with c_run:
        run_clicked = st.button("▶️ Run Query", type="primary", use_container_width=True)
    with c_exp:
        explain_clicked = st.button("📖 Explain SQL", use_container_width=True)

    if run_clicked and user_sql.strip():
        try:
            result = query_db(conn, user_sql.strip())
            rows, cols = len(result), len(result.columns)
            st.markdown(
                f'<div class="alert-success">✅ Query executed — <b>{rows}</b> rows × <b>{cols}</b> columns returned.</div>',
                unsafe_allow_html=True
            )
            # Mini summary metric cards for numeric columns
            num_cols = result.select_dtypes(include="number").columns.tolist()
            if num_cols:
                sm = st.columns(min(len(num_cols), 4))
                for i, nc in enumerate(num_cols[:4]):
                    with sm[i]:
                        st.markdown(
                            f'<div class="metric-card" style="padding:14px;">'
                            f'<div class="metric-label">{nc}</div>'
                            f'<div class="metric-value" style="font-size:1.4rem;color:#6366f1;">'
                            f'{int(result[nc].sum())}</div>'
                            f'<div style="font-size:0.72rem;color:#64748b;">'
                            f'avg {round(result[nc].mean(),1)} · max {result[nc].max()}</div>'
                            f'</div>',
                            unsafe_allow_html=True
                        )
            st.dataframe(result, use_container_width=True, height=380)
            csv_out = result.to_csv(index=False).encode("utf-8")
            st.download_button("⬇️ Export Results as CSV", csv_out, "query_results.csv", "text/csv")
        except Exception as e:
            st.markdown(
                f'<div class="alert-danger">❌ SQL Error: <code>{e}</code></div>',
                unsafe_allow_html=True
            )

    if explain_clicked and user_sql.strip():
        st.markdown('<div class="section-header">📖 SQL Clause Explanation</div>', unsafe_allow_html=True)
        upper = user_sql.upper()
        clause_map = [
            ("SELECT",   "SELECT",    "Specifies which columns or expressions to retrieve."),
            ("FROM",     "FROM",      "Identifies the source table(s) to query."),
            ("JOIN",     "JOIN",      "Combines rows from two tables on a matching column (StudentID)."),
            ("WHERE",    "WHERE",     "Filters individual rows BEFORE grouping."),
            ("GROUP BY", "GROUP BY",  "Groups rows sharing the same value so aggregate functions apply per group."),
            ("HAVING",   "HAVING",    "Filters GROUPS after GROUP BY — used with COUNT, SUM, AVG, etc."),
            ("ORDER BY", "ORDER BY",  "Sorts the final result ASC (default) or DESC."),
            ("LIMIT",    "LIMIT",     "Caps the number of rows returned."),
            ("COUNT",    "COUNT()",   "Aggregate: counts rows in each group."),
            ("SUM",      "SUM()",     "Aggregate: adds up numeric values within each group."),
            ("AVG",      "AVG()",     "Aggregate: computes the arithmetic mean of a numeric column."),
            ("ROUND",    "ROUND()",   "Rounds a numeric value to N decimal places."),
            ("CASE",     "CASE WHEN", "Conditional expression — like IF/ELSE inside SQL."),
            ("SELECT.*SELECT", "Subquery", "A nested SELECT evaluated first and used by the outer query."),
        ]
        for kw, label, expl in clause_map:
            if kw in upper:
                st.markdown(
                    f'<div style="display:flex;gap:12px;align-items:flex-start;margin:5px 0;'
                    f'padding:10px 14px;background:rgba(30,41,59,0.5);border-radius:8px;'
                    f'border-left:3px solid #6366f1;">'
                    f'<code style="color:#a5b4fc;min-width:120px;font-size:0.82rem;">{label}</code>'
                    f'<span style="color:#94a3b8;font-size:0.85rem;">{expl}</span></div>',
                    unsafe_allow_html=True
                )

    st.markdown("<br>", unsafe_allow_html=True)
    with st.expander("📖 Database Schema Reference"):
        sc1, sc2 = st.columns(2)
        with sc1:
            st.markdown("""**Table: `attendance_records` (SQL/SQLite)**
| Column | Type | Key |
|---|---|---|
| RecordID | INTEGER | PRIMARY KEY |
| StudentID | INTEGER | FOREIGN KEY |
| Date | TEXT (YYYY-MM-DD) | — |
| Status | TEXT | Present/Absent/Late |
| Reason | TEXT | — |
| SubjectCode | TEXT | — |
| MarkedBy | TEXT | — |""")
        with sc2:
            st.markdown("""**View: `students_view`  (loaded from CSV)**
| Column | Type | Key |
|---|---|---|
| StudentID | INT | PRIMARY KEY |
| Name | TEXT | — |
| Grade | TEXT | — |
| Gender | TEXT | — |
| City | TEXT | — |

> Join: `ar.StudentID = sv.StudentID`""")

    with st.expander("📚 SQL Concepts Quick Reference"):
        st.markdown("""
| Clause | Purpose | Example |
|---|---|---|
| `COUNT(*)` | Count rows | `COUNT(*) AS Total` |
| `SUM(expr)` | Sum values | `SUM(CASE WHEN Status='Absent' THEN 1 ELSE 0 END)` |
| `AVG(col)` | Average | `AVG(score)` |
| `ROUND(x,n)` | Round decimals | `ROUND(val*100.0/total, 2)` |
| `GROUP BY` | Group rows | `GROUP BY Status` |
| `HAVING` | Filter groups | `HAVING COUNT(*) > 3` |
| `JOIN` | Combine tables | `JOIN students_view sv ON ar.StudentID = sv.StudentID` |
| `CASE WHEN` | Conditional | `CASE WHEN pct < 75 THEN 'At Risk' ELSE 'Safe' END` |
| `ORDER BY` | Sort results | `ORDER BY AbsenceCount DESC` |
| `LIMIT` | Cap rows | `LIMIT 20` |
""")


'''

with open("app.py", "r", encoding="utf-8") as f:
    content = f.read()

START = "# PAGE 4 — SQL QUERY WORKBENCH"
END   = "# PAGE 5 — ANALYTICS"

si = content.find(START)
ei = content.find(END)

assert si != -1, "Start marker not found!"
assert ei != -1, "End marker not found!"

final = content[:si] + NEW_SECTION + content[ei:]

with open("app.py", "w", encoding="utf-8") as f:
    f.write(final)

print(f"[OK] Patched! Total lines: {final.count(chr(10))}")
