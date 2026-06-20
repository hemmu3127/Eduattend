# 📚 EduAttend: Student Attendance Analytics Dashboard

A comprehensive full-stack Streamlit application for educational institutions to manage, analyze, and visualize student attendance records with actionable insights.

## ✨ Features

- **📊 Interactive Dashboard**: Real-time attendance overview with 6+ chart types
- **👥 Student Demographics Management**: Full CRUD operations for student profiles via CSV
- **📝 Attendance Logging**: Robust SQLite/MySQL-backed attendance record management
- **📈 Advanced Analytics**: Pandas-powered aggregations and statistical analysis
- **📉 Rich Visualizations**: Matplotlib & Seaborn charts for data insights
- **📋 Project Reports**: Comprehensive 7-section academic reports
- **🔍 SQL Query Interface**: Direct database queries for detailed insights
- **🎯 Realistic Data Generation**: Sample student and attendance data for testing

## 🛠️ Tech Stack

- **Backend Framework**: Streamlit
- **Data Processing**: Pandas, NumPy
- **Database**: SQLite/MySQL
- **Visualization**: Matplotlib, Seaborn
- **Language**: Python 3.7+

## 📋 Requirements

```
streamlit>=1.35.0
pandas>=2.0.0
matplotlib>=3.7.0
seaborn>=0.12.0
```

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone <repository-url>
cd eduattend_analytics
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Generate Sample Data

Run this **once** to create initial student and attendance records:

```bash
python generate_attendance_data.py
```

This generates:
- `students_demographics.csv` - 100 student profiles
- `attendance_records.sql` - MySQL schema + 100+ attendance log entries

### 4. Launch the Dashboard

```bash
streamlit run app.py
```

The application will open at `http://localhost:8501`

## 📁 Project Structure

```
eduattend_analytics/
├── app.py                          # Main Streamlit dashboard application
├── generate_attendance_data.py      # Data generation script (run once)
├── attendance_records.sql           # SQL schema and initial data
├── students_demographics.csv        # Student profile data (CSV)
├── requirements.txt                 # Python dependencies
└── README.md                        # This file
```

## 📊 Database Schema

### Students Table
| Field | Type | Description |
|-------|------|-------------|
| student_id | INT | Unique student identifier |
| name | VARCHAR | Student full name |
| grade | VARCHAR | Class/Grade (10-A, 10-B, etc.) |
| email | VARCHAR | Student email |
| parent_contact | VARCHAR | Parent phone number |

### Attendance Table
| Field | Type | Description |
|-------|------|-------------|
| attendance_id | INT | Unique record ID |
| student_id | INT | Reference to student |
| date | DATE | Attendance date |
| subject | VARCHAR | Subject code (MATH101, ENG201, etc.) |
| status | ENUM | Present, Absent, or Late |
| reason | VARCHAR | Absence/Late reason |
| teacher_name | VARCHAR | Class teacher name |

## 🎯 Key Features Explained

### Student Management
- View all student demographics
- Add new student profiles
- Edit student information
- Delete student records (with cascade)

### Attendance Tracking
- Log daily attendance for students
- Record absence/late reasons
- Generate attendance reports by:
  - Individual student
  - Grade/Class section
  - Subject
  - Time period

### Analytics & Reports
- Attendance percentage by student/grade
- Subject-wise attendance trends
- Early warning system for chronic absentees
- Monthly/yearly attendance summaries
- Teacher-wise attendance patterns

## 💡 Usage Tips

1. **First Run**: Execute `generate_attendance_data.py` to populate the database
2. **Data Updates**: Edit `students_demographics.csv` directly or use the dashboard interface
3. **Custom Queries**: Use the SQL query interface to run custom analytics
4. **Visualization Export**: Download charts directly from Streamlit interface

## 🔧 Configuration

Key configuration constants in `app.py`:

```python
GRADES   = ["10-A", "10-B", "11-A", "11-B", "12-A", "12-B"]
SUBJECTS = ["MATH101", "ENG201", "SCI301", "HIN401", "SST501", "CS601"]
STATUSES = ["Present", "Absent", "Late"]
```

Modify these to match your institution's structure.

## 📈 Future Enhancements

- [ ] User authentication & role-based access
- [ ] SMS/Email notifications for absentees
- [ ] Parent portal for attendance tracking
- [ ] Predictive analytics for at-risk students
- [ ] Multi-institution support
- [ ] REST API for third-party integrations
- [ ] Dark mode & responsive UI improvements

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📝 License

This project is open source and available under the MIT License.

## 📧 Support

For issues, questions, or suggestions, please open an issue in the repository.

---

**Version**: 1.0.0  
**Last Updated**: 2026-06-20  
**Created for**: Educational Institution Attendance Management
