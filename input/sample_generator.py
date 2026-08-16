import os
import pandas as pd

def generate_sample_files(output_dir: str = "input"):
    os.makedirs(output_dir, exist_ok=True)
    
    # 1. Faculty Preferences (20 Faculty members)
    preferences_data = [
        {"Faculty_ID": "F001", "Faculty_Name": "Dr. Ravi Sharma", "Preference_1": "ML", "Preference_2": "AI", "Preference_3": "DBMS", "Preference_4": "Python", "Preference_5": "Cloud"},
        {"Faculty_ID": "F002", "Faculty_Name": "Prof. Kumar Swamy", "Preference_1": "DBMS", "Preference_2": "AI", "Preference_3": "ML", "Preference_4": "Python", "Preference_5": "Cloud"},
        {"Faculty_ID": "F003", "Faculty_Name": "Dr. Priya Verma", "Preference_1": "AI", "Preference_2": "ML", "Preference_3": "Python", "Preference_4": "DBMS", "Preference_5": "Cloud"},
        {"Faculty_ID": "F004", "Faculty_Name": "Dr. Anish Reddy", "Preference_1": "Python", "Preference_2": "Cloud", "Preference_3": "ML", "Preference_4": "AI", "Preference_5": "DBMS"},
        {"Faculty_ID": "F005", "Faculty_Name": "Prof. Sunita Gupta", "Preference_1": "Cloud", "Preference_2": "Python", "Preference_3": "DBMS", "Preference_4": "ML", "Preference_5": "AI"},
        {"Faculty_ID": "F006", "Faculty_Name": "Dr. Rajesh Iyer", "Preference_1": "ML", "Preference_2": "Python", "Preference_3": "AI", "Preference_4": "Cloud", "Preference_5": "DBMS"},
        {"Faculty_ID": "F007", "Faculty_Name": "Prof. Meena Patel", "Preference_1": "DBMS", "Preference_2": "Cloud", "Preference_3": "Python", "Preference_4": "ML", "Preference_5": "AI"},
        {"Faculty_ID": "F008", "Faculty_Name": "Dr. Vikram Singh", "Preference_1": "Cloud", "Preference_2": "ML", "Preference_3": "AI", "Preference_4": "Python", "Preference_5": "DBMS"},
        {"Faculty_ID": "F009", "Faculty_Name": "Dr. Lakshmi N", "Preference_1": "AI", "Preference_2": "DBMS", "Preference_3": "ML", "Preference_4": "Cloud", "Preference_5": "Python"},
        {"Faculty_ID": "F010", "Faculty_Name": "Prof. Suresh Kumar", "Preference_1": "Python", "Preference_2": "DBMS", "Preference_3": "Cloud", "Preference_4": "AI", "Preference_5": "ML"},
        {"Faculty_ID": "F011", "Faculty_Name": "Dr. Kavita Roy", "Preference_1": "ML", "Preference_2": "AI", "Preference_3": "Cloud", "Preference_4": "Python", "Preference_5": "DBMS"},
        {"Faculty_ID": "F012", "Faculty_Name": "Prof. Arjun Nair", "Preference_1": "DBMS", "Preference_2": "ML", "Preference_3": "Python", "Preference_4": "AI", "Preference_5": "Cloud"},
        {"Faculty_ID": "F013", "Faculty_Name": "Dr. Sneha Hegde", "Preference_1": "AI", "Preference_2": "Python", "Preference_3": "Cloud", "Preference_4": "ML", "Preference_5": "DBMS"},
        {"Faculty_ID": "F014", "Faculty_Name": "Dr. Manoj Joshi", "Preference_1": "Cloud", "Preference_2": "DBMS", "Preference_3": "ML", "Preference_4": "AI", "Preference_5": "Python"},
        {"Faculty_ID": "F015", "Faculty_Name": "Prof. Deepa Rao", "Preference_1": "Python", "Preference_2": "AI", "Preference_3": "ML", "Preference_4": "Cloud", "Preference_5": "DBMS"},
        {"Faculty_ID": "F016", "Faculty_Name": "Dr. Sanjay Deshmukh", "Preference_1": "ML", "Preference_2": "DBMS", "Preference_3": "AI", "Preference_4": "Python", "Preference_5": "Cloud"},
        {"Faculty_ID": "F017", "Faculty_Name": "Prof. Divya K", "Preference_1": "DBMS", "Preference_2": "AI", "Preference_3": "Cloud", "Preference_4": "ML", "Preference_5": "Python"},
        {"Faculty_ID": "F018", "Faculty_Name": "Dr. Rohit Agarwal", "Preference_1": "AI", "Preference_2": "Cloud", "Preference_3": "Python", "Preference_4": "DBMS", "Preference_5": "ML"},
        {"Faculty_ID": "F019", "Faculty_Name": "Dr. Pooja Sharma", "Preference_1": "Python", "Preference_2": "ML", "Preference_3": "DBMS", "Preference_4": "AI", "Preference_5": "Cloud"},
        {"Faculty_ID": "F020", "Faculty_Name": "Prof. Amit Saxena", "Preference_1": "Cloud", "Preference_2": "AI", "Preference_3": "Python", "Preference_4": "ML", "Preference_5": "DBMS"},
    ]

    # 2. Faculty Experience & Qualification
    experience_data = [
        # F001
        {"Faculty_ID": "F001", "Subject": "ML", "Qualification": "PhD CSE", "Skill_Level": "Expert", "Experience_Years": 8},
        {"Faculty_ID": "F001", "Subject": "AI", "Qualification": "PhD CSE", "Skill_Level": "Advanced", "Experience_Years": 5},
        {"Faculty_ID": "F001", "Subject": "Python", "Qualification": "PhD CSE", "Skill_Level": "Intermediate", "Experience_Years": 4},
        # F002
        {"Faculty_ID": "F002", "Subject": "DBMS", "Qualification": "PhD CSE", "Skill_Level": "Expert", "Experience_Years": 10},
        {"Faculty_ID": "F002", "Subject": "AI", "Qualification": "PhD CSE", "Skill_Level": "Intermediate", "Experience_Years": 3},
        {"Faculty_ID": "F002", "Subject": "ML", "Qualification": "PhD CSE", "Skill_Level": "Advanced", "Experience_Years": 4},
        # F003
        {"Faculty_ID": "F003", "Subject": "AI", "Qualification": "M.Tech AI", "Skill_Level": "Expert", "Experience_Years": 7},
        {"Faculty_ID": "F003", "Subject": "ML", "Qualification": "M.Tech AI", "Skill_Level": "Expert", "Experience_Years": 6},
        {"Faculty_ID": "F003", "Subject": "Python", "Qualification": "M.Tech AI", "Skill_Level": "Advanced", "Experience_Years": 5},
        # F004
        {"Faculty_ID": "F004", "Subject": "Python", "Qualification": "M.Tech CSE", "Skill_Level": "Expert", "Experience_Years": 6},
        {"Faculty_ID": "F004", "Subject": "Cloud", "Qualification": "M.Tech CSE", "Skill_Level": "Advanced", "Experience_Years": 4},
        # F005
        {"Faculty_ID": "F005", "Subject": "Cloud", "Qualification": "M.Tech CSE", "Skill_Level": "Expert", "Experience_Years": 9},
        {"Faculty_ID": "F005", "Subject": "Python", "Qualification": "M.Tech CSE", "Skill_Level": "Advanced", "Experience_Years": 5},
        {"Faculty_ID": "F005", "Subject": "DBMS", "Qualification": "M.Tech CSE", "Skill_Level": "Intermediate", "Experience_Years": 3},
        # F006
        {"Faculty_ID": "F006", "Subject": "ML", "Qualification": "PhD Data Science", "Skill_Level": "Expert", "Experience_Years": 7},
        {"Faculty_ID": "F006", "Subject": "Python", "Qualification": "PhD Data Science", "Skill_Level": "Advanced", "Experience_Years": 5},
        # F007
        {"Faculty_ID": "F007", "Subject": "DBMS", "Qualification": "M.Tech CSE", "Skill_Level": "Expert", "Experience_Years": 8},
        {"Faculty_ID": "F007", "Subject": "Cloud", "Qualification": "M.Tech CSE", "Skill_Level": "Advanced", "Experience_Years": 4},
        # F008
        {"Faculty_ID": "F008", "Subject": "Cloud", "Qualification": "PhD IT", "Skill_Level": "Expert", "Experience_Years": 8},
        {"Faculty_ID": "F008", "Subject": "ML", "Qualification": "PhD IT", "Skill_Level": "Intermediate", "Experience_Years": 3},
        # F009
        {"Faculty_ID": "F009", "Subject": "AI", "Qualification": "PhD AI", "Skill_Level": "Expert", "Experience_Years": 9},
        {"Faculty_ID": "F009", "Subject": "DBMS", "Qualification": "PhD AI", "Skill_Level": "Advanced", "Experience_Years": 4},
        # F010
        {"Faculty_ID": "F010", "Subject": "Python", "Qualification": "M.Tech CSE", "Skill_Level": "Expert", "Experience_Years": 7},
        {"Faculty_ID": "F010", "Subject": "DBMS", "Qualification": "M.Tech CSE", "Skill_Level": "Advanced", "Experience_Years": 4},
        # F011
        {"Faculty_ID": "F011", "Subject": "ML", "Qualification": "M.Tech CSE", "Skill_Level": "Expert", "Experience_Years": 6},
        {"Faculty_ID": "F011", "Subject": "AI", "Qualification": "M.Tech CSE", "Skill_Level": "Advanced", "Experience_Years": 4},
        # F012
        {"Faculty_ID": "F012", "Subject": "DBMS", "Qualification": "PhD CSE", "Skill_Level": "Expert", "Experience_Years": 9},
        {"Faculty_ID": "F012", "Subject": "ML", "Qualification": "PhD CSE", "Skill_Level": "Advanced", "Experience_Years": 5},
        # F013
        {"Faculty_ID": "F013", "Subject": "AI", "Qualification": "M.Tech AI", "Skill_Level": "Expert", "Experience_Years": 5},
        {"Faculty_ID": "F013", "Subject": "Python", "Qualification": "M.Tech AI", "Skill_Level": "Advanced", "Experience_Years": 4},
        # F014
        {"Faculty_ID": "F014", "Subject": "Cloud", "Qualification": "PhD CSE", "Skill_Level": "Expert", "Experience_Years": 7},
        {"Faculty_ID": "F014", "Subject": "DBMS", "Qualification": "PhD CSE", "Skill_Level": "Advanced", "Experience_Years": 5},
        # F015
        {"Faculty_ID": "F015", "Subject": "Python", "Qualification": "M.Tech CSE", "Skill_Level": "Expert", "Experience_Years": 8},
        {"Faculty_ID": "F015", "Subject": "AI", "Qualification": "M.Tech CSE", "Skill_Level": "Intermediate", "Experience_Years": 3},
        # F016
        {"Faculty_ID": "F016", "Subject": "ML", "Qualification": "PhD CSE", "Skill_Level": "Expert", "Experience_Years": 10},
        {"Faculty_ID": "F016", "Subject": "DBMS", "Qualification": "PhD CSE", "Skill_Level": "Advanced", "Experience_Years": 6},
        # F017
        {"Faculty_ID": "F017", "Subject": "DBMS", "Qualification": "M.Tech CSE", "Skill_Level": "Expert", "Experience_Years": 7},
        {"Faculty_ID": "F017", "Subject": "AI", "Qualification": "M.Tech CSE", "Skill_Level": "Advanced", "Experience_Years": 4},
        # F018
        {"Faculty_ID": "F018", "Subject": "AI", "Qualification": "PhD AI", "Skill_Level": "Expert", "Experience_Years": 8},
        {"Faculty_ID": "F018", "Subject": "Cloud", "Qualification": "PhD AI", "Skill_Level": "Advanced", "Experience_Years": 5},
        # F019
        {"Faculty_ID": "F019", "Subject": "Python", "Qualification": "M.Tech Data Science", "Skill_Level": "Expert", "Experience_Years": 6},
        {"Faculty_ID": "F019", "Subject": "ML", "Qualification": "M.Tech Data Science", "Skill_Level": "Advanced", "Experience_Years": 4},
        # F020
        {"Faculty_ID": "F020", "Subject": "Cloud", "Qualification": "M.Tech CSE", "Skill_Level": "Expert", "Experience_Years": 7},
        {"Faculty_ID": "F020", "Subject": "AI", "Qualification": "M.Tech CSE", "Skill_Level": "Advanced", "Experience_Years": 4},
    ]

    pref_df = pd.DataFrame(preferences_data)
    exp_df = pd.DataFrame(experience_data)

    pref_path = os.path.join(output_dir, "faculty_preferences.xlsx")
    exp_path = os.path.join(output_dir, "faculty_experience.xlsx")

    pref_df.to_excel(pref_path, index=False)
    exp_df.to_excel(exp_path, index=False)
    print(f"Sample files generated at {pref_path} and {exp_path}")

if __name__ == "__main__":
    generate_sample_files()
