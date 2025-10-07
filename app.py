from flask import Flask, render_template, request, send_from_directory, url_for
import pandas as pd
import pickle
import os

from utils.preprocessing import clean_text
from utils.visualization import plot_expense_distribution
from utils.helpers import save_uploaded_file, delete_file

app = Flask(__name__)

# --- Configuration ---
UPLOAD_FOLDER = 'uploads'
CHART_FOLDER = os.path.join('static', 'charts')
MODEL_FOLDER = 'models'

# --- Ensure Directories Exist ---
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(CHART_FOLDER, exist_ok=True)

# --- Load Model and Vectorizer ---
try:
    with open(os.path.join(MODEL_FOLDER, "model.pkl"), "rb") as f:
        model = pickle.load(f)
    with open(os.path.join(MODEL_FOLDER, "vectorizer.pkl"), "rb") as f:
        vectorizer = pickle.load(f)
except FileNotFoundError:
    raise FileNotFoundError(
        "Model or vectorizer not found in the 'models' folder. "
        "Please run the training notebook first to generate the .pkl files."
    )

# --- Routes ---
@app.route('/')
def home():
    """Renders the home page."""
    return render_template('index.html')


@app.route('/predict', methods=['POST'])
def predict():
    """Handles both single transaction and file upload predictions."""
    if 'file' in request.files and request.files['file'].filename != '':
        file = request.files['file']
        file_path = save_uploaded_file(file, UPLOAD_FOLDER)

        try:
            # ##################################################################
            # ## START OF UPGRADE: Read both CSV and Excel files            ##
            # ##################################################################
            filename = file.filename
            _, file_extension = os.path.splitext(filename)

            if file_extension == '.csv':
                data = pd.read_csv(file_path, encoding='utf-8', on_bad_lines='warn')
            elif file_extension in ['.xlsx', '.xls']:
                data = pd.read_excel(file_path)
            else:
                raise ValueError(f"Unsupported file format: '{file_extension}'. Please upload a CSV or Excel file.")
            # ##################################################################
            # ## END OF UPGRADE                                               ##
            # ##################################################################

            # Clean and standardize the column headers
            cleaned_columns = [col.strip() for col in data.columns]
            standardized_columns = [col.title() for col in cleaned_columns]
            data.columns = standardized_columns

            # Validate that the required columns exist
            if 'Description' not in data.columns or 'Amount' not in data.columns:
                found_columns = ", ".join(list(data.columns))
                error_message = (
                    f"Upload failed. Required columns 'Description' and 'Amount' not found.\n"
                    f"Columns that WERE found: [{found_columns}].\n"
                    f"Please make sure your uploaded file has the correct columns."
                )
                raise ValueError(error_message)

            # Predict categories and add them as a new column
            descriptions_to_predict = data['Description'].astype(str).apply(clean_text)
            X = vectorizer.transform(descriptions_to_predict)
            data['Predicted_Category'] = model.predict(X)

            # Ensure the 'Amount' column is numeric for the chart
            data['Amount'] = data['Amount'].astype(str).str.replace(r'[₹,$,€]', '', regex=True)
            data['Amount'] = pd.to_numeric(data['Amount'], errors='coerce').fillna(0)

            # Generate chart and prepare data for display
            chart_path = plot_expense_distribution(data, category_column='Predicted_Category', output_dir=CHART_FOLDER)
            output_csv = os.path.join(UPLOAD_FOLDER, "categorized_results.csv")
            data.to_csv(output_csv, index=False)
            
            delete_file(file_path)

            return render_template(
                'result.html',
                table_data=data.to_dict(orient='records'),
                chart_path=chart_path,
                download_link=url_for('download_file', filename='categorized_results.csv')
            )

        except Exception as e:
            delete_file(file_path)
            return render_template('result.html', prediction=f"Error: {str(e)}")

    # --- Case 2: Single Text Input ---
    else:
        # (This part remains unchanged)
        desc = request.form.get('description', '').strip()
        if not desc:
            return render_template('result.html', prediction="Please enter a description.")

        try:
            cleaned_desc = clean_text(str(desc))
            X_new = vectorizer.transform([cleaned_desc])
            prediction = model.predict(X_new)[0]
            
            return render_template('result.html', prediction=prediction)

        except Exception as e:
            return render_template('result.html', prediction=f"Error: {str(e)}")


@app.route('/download/<filename>')
def download_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename, as_attachment=True)


if __name__ == "__main__":
    app.run(debug=True)