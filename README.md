# final-project

Sleep Health Explorer
Project Overview:

Sleep Health Explorer is an interactive data visualization application that explores relationships between sleep habits, lifestyle factors, sleep quality, and stress levels. Built using Python, Streamlit, FastAPI, and SQLite, the application allows users to explore patterns through interactive charts, filters, and comparisons.

Features
Sam: 
    Sleep Duration Analysis: 
        Examines sleep quality and stress levels across different sleep durations. The feature takes in the number that the client reports as their sleep duration. The app then calls the endpoint used for FastAPI ("/sleep/stats") and fetches the required data. The required data is all of the rows with the same reported sleep duration, which is then averaged to approximate the user’s sleep experience. The averaged sleep quality and stress levels are then returned and displayed, along with a line chart and a normalized area chart.
    
        Test Case: I made two test cases, “test_get_sleep_stats” and “test_get_sleep_stats_with_filter”. The first test case makes sure that the endpoint gets a 200 status code and ensures that it can access the dataset. The second test case does the same thing, but this time also checks to make sure that it returns the correct data (i.e., the data that aligns with the client’s sleep duration), rather than returning all 400 columns.

Jacy: 
    Sleep Disorder Insights: 
        Compares average sleep quality and stress levels across different sleep disorder categories. Users can select insomnia, sleep apnea, or no reported sleep disorder to explore the differences. The app calls the FastAPI endpoint (/sleep/disorders), which retrieves data from SQLite and groups the records by sleep disorder. It then calculates the average sleep quality and stress levels for each group and displays the results through interactive charts. I also added caching to reuse results from repeated requests and logging to track API activity.
        
        Test Case: I created two test cases, test_get_sleep_disorder_stats and test_sleep_disorder_cache. The first checks that the endpoint returns a successful status code and includes the expected sleep disorder statistics. The second checks that repeated requests use the cached results instead of retrieving the same data again.

Bridget: 
    Age & Gender Analysis: 
        Explores sleep-related patterns across age and gender groups. The feature sends age, range, and gender to /sleep/profile endpoint in FastAPI. API loads the records from SQLite and keeps the people in your age window and gender, averaging their sleep duration, quality, and stress. Streamlit draws the numbers & bar charts.

        Test Case: I created “test_sleep_profile_no_matches”, which asks the API for a profile that nobody in the data can match: age 90 with a range of 0, so only 90-year-olds count. It checks that the API still responds normally, with a count of 0 and no group averages, instead of crashing, so the Streamlit page can show a "no one matches" message.
Kaelyn: 
    Occupation Analysis: 
        This feature allows users to explore how sleep duration, sleep quality, and stress levels differ across different occupations. The Fast-API groups the sleep records by occupation and calculates the average sleep duration, sleep quality, and stress level. The Streamlit application then retrieves this information and allows users to select an occupation from the dropdown menu  and receive these statistics along with visual comparisons.

        Test Case: My first test case checks that the /occupation-summary endpoint successfully returns occupation data with all required data fields. My second test simulates an empty dataset using monkeypatch and verifies that the API correctly returns a 400 error with the message, “No sleep records available”.

The application uses API response caching to reuse results for repeated requests. Cached results are invalidated when the stored dataset is uploaded or processed.

Installation and Setup:

Clone the repository:
    git clone https://github.com/Kaelyn-hub/final-project.git
    cd final-project/sleep-lifestyle-api

Create and activate a virtual environment:
    python3 -m venv .venv
    source .venv/bin/activate

Install the required dependencies:
    python -m pip install -r requirements.txt

Running the Application
    Start the FastAPI server:
        python -m uvicorn main:app --reload
    API documentation: http://127.0.0.1:8000/docs

    In a second terminal, navigate to sleep-lifestyle-api, activate the virtual environment, and start Streamlit:
        source .venv/bin/activate
        python -m streamlit run streamlit_files/streamlit_app.py
        Streamlit application: http://localhost:8501
Both FastAPI and Streamlit must be running for the application to function.

Dataset:

The project uses the Sleep Health and Lifestyle Dataset, available on Kaggle:
https://www.kaggle.com/datasets/uom190346a/sleep-health-and-lifestyle-dataset
The dataset contains 374 records with information about sleep duration, sleep quality, stress levels, sleep disorders, age, gender, occupation, and other lifestyle and health-related variables.
To load the dataset, start FastAPI and use the POST /upload endpoint at http://127.0.0.1:8000/docs to upload the CSV file.
The application expects the original dataset column names when uploading data.

Running Tests:

The project uses Pytest for automated API testing.
From the sleep-lifestyle-api directory, run:
python -m pytest tests/ -v
