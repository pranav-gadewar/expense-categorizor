import matplotlib.pyplot as plt
import os

def plot_expense_distribution(df, category_column='Predicted_Category', output_dir='static/charts'):
    """
    Create and save a pie chart of expense categories.
    Returns the path to the saved chart.
    """
    if category_column not in df.columns:
        raise ValueError(f"'{category_column}' column not found in DataFrame")

    # Count each category
    category_counts = df[category_column].value_counts()

    # Create chart
    plt.figure(figsize=(6, 6))
    category_counts.plot(kind='pie', autopct='%1.1f%%', startangle=90, shadow=True)
    plt.title('Expense Distribution by Category')
    plt.ylabel('')

    # Save chart
    os.makedirs(output_dir, exist_ok=True)
    chart_path = os.path.join(output_dir, 'expense_distribution.png')
    plt.savefig(chart_path)
    plt.close()

    return chart_path
