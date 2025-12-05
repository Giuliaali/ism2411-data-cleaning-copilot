"""
data_cleaning.py

I wrote this script for my ISM 2411 class at USF.
The goal is to take a messy sales CSV file, clean it up,
and save a new CSV that is easier to use for analysis.

Main things I do here:
- load the raw CSV file
- fix column names so they are consistent
- remove extra spaces from text
- handle missing values in price and quantity
- remove rows with negative price or quantity
"""

import pandas as pd


# I use this function just to load the CSV into a pandas DataFrame.
# Keeping it in its own function makes the main code cleaner.
def load_data(file_path: str) -> pd.DataFrame:
    """
    Read the raw sales CSV file from the given path
    and return it as a pandas DataFrame.
    """
    df = pd.read_csv(file_path)
    raw_copy = df.copy()
    return raw_copy


# In this function I standardize column names so they are easier to work with.
# I do lowercase, strip spaces, and replace spaces with underscores.
def clean_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """
    Standardize column names by removing extra spaces,
    converting to lowercase, and replacing spaces with underscores.
    """
    fixed_df = df.copy()
    fixed_df.columns = (
        fixed_df.columns.str.strip().str.lower().str.replace(" ", "_")
    )
    return fixed_df


# Here I remove extra whitespace from any text columns.
# This helps avoid issues like "Shoes" vs "Shoes   " being treated as different.
def strip_text_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Strip leading/trailing whitespace AND clean inner spaces inside quoted text.
    Also standardize to title case for consistency (optional but nice).
    """
    cleaned_df = df.copy()

    text_columns = cleaned_df.select_dtypes(include=["object"]).columns

    for col in text_columns:
        # Remove outer whitespace
        cleaned_df[col] = cleaned_df[col].astype(str).str.strip()

        # Remove extra spaces *inside* quotes: " electronics " -> "electronics"
        cleaned_df[col] = cleaned_df[col].str.replace(r'"\s*([^"]*?)\s*"', r'"\1"', regex=True)

        # Optional: standardize inner text to title case (Office, Electronics, etc.)
        cleaned_df[col] = cleaned_df[col].str.replace(
            r'"([^"]+)"',
            lambda m: '"' + m.group(1).strip().title() + '"',
            regex=True
        )

    return cleaned_df

# This optional step makes product names consistent.
# Some names have extra spaces or different capitalization,
# so I collapse multiple spaces and convert them to Title Case.
def normalize_product_names(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean product names by fixing spacing and capitalization,
    while keeping 'USB' fully uppercase.
    """
    cleaned_df = df.copy()

    if "prodname" in cleaned_df.columns:
        def clean_name(name):
            if pd.isna(name):
                return name

            # Remove any extra spaces inside the name
            name = " ".join(name.strip().split())

            # Make everything lowercase first
            lower_name = name.lower()

            # Preserve 'USB' acronym
            lower_name = lower_name.replace("usb", "USB")

            # Capitalize each word except the acronym
            words = lower_name.split()
            final_words = [
                "USB" if w == "USB" else w.capitalize()
                for w in words
            ]

            return " ".join(final_words)

        cleaned_df["prodname"] = cleaned_df["prodname"].astype(str).apply(clean_name)

    return cleaned_df

# In this step I deal with missing and invalid values for price and quantity.
# I convert them to numbers and then drop rows where these values are missing.
# I am choosing to drop them to keep the dataset consistent.
def handle_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convert price and qty to numeric and drop rows
    where these values are missing.
    """
    cleaned_df = df.copy()

    # Convert columns to numeric
    for col in ["price", "qty"]:
        if col in cleaned_df.columns:
            cleaned_df[col] = pd.to_numeric(cleaned_df[col], errors="coerce")

    # Drop rows with missing price or qty
    cleaned_df = cleaned_df.dropna(subset=["price", "qty"])

    return cleaned_df


# Finally, I remove clearly invalid rows.
# In this simple sales dataset, negative price or quantity does not make sense,
# so I treat those as data entry errors and drop them.
def remove_invalid_rows(df: pd.DataFrame) -> pd.DataFrame:
    """Remove rows where price or qty is negative."""
    cleaned_df = df.copy()

    cleaned_df = cleaned_df[cleaned_df["price"] >= 0]
    cleaned_df = cleaned_df[cleaned_df["qty"] >= 0]

    return cleaned_df


# This block runs the whole cleaning pipeline when I run the file directly.
if __name__ == "__main__":
    # Paths for the raw and cleaned files inside my project structure.
    raw_path = "data/raw/sales_data_raw.csv"
    cleaned_path = "data/processed/sales_data_clean.csv"

    # 1. Load the raw data
    print("Loading raw data...")
    df_raw = load_data(raw_path)

    # 2. Fix column names
    print("Cleaning column names...")
    df_clean = clean_column_names(df_raw)

    # 3. Strip extra spaces from text columns
    print("Stripping whitespace from text columns...")
    df_clean = strip_text_columns(df_clean)

    # New Step: normalize product names
    print("Normalizing product names...")
    df_clean = normalize_product_names(df_clean)

    # 4. Handle missing prices and quantities
    print("Handling missing values...")
    df_clean = handle_missing_values(df_clean)

    # 5. Remove negative prices and quantities
    print("Removing invalid rows (negative price or quantity)...")
    df_clean = remove_invalid_rows(df_clean)

    # 6. Save the final cleaned data
    df_clean.to_csv(cleaned_path, index=False)

    print("Cleaning complete. Full cleaned dataset:")
    print(df_clean.to_string())

