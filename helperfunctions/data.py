import pandas as pd
from pandas.api.types import is_numeric_dtype
import numpy as np

# Load in a data set from a csv file
# Parameters: file path to csv
# Returns: dataframe
def load_csv(file_path):
    try:
        data = pd.read_csv(file_path)
        return data
    except Exception as e:
        print(f"Error Loading CSV File: {e}")
        return None

# Counts the total number of missing values in a dataframe
# Parameters: dataframe
# Returns: total missing values
def count_total_na(data : pd.DataFrame) -> int:
    if data is None:
        return -1
    return data.isna().sum().sum()

# Replaces all missing values in a numeric type column with its median value
# Parameters: dataframe, column name
# Returns: dataframe
def fill_na_median(data : pd.DataFrame, column : str) -> pd.DataFrame:
    if data is None:
        return
    
    if data[column].isna().sum() > 0 and is_numeric_dtype(data[column]):
        data[column] = data[column].fillna(data[column].median())

    return data

# Drops columns with total number of missing values that exceed desired proportion
# Parameters: dataframe, max allowed proportion
# Returns: dataframe
def drop_excessive_na_columns(data : pd.DataFrame, proportion : float = 0.50) -> pd.DataFrame:
    if data is None:
        return data
    for column in data.columns:
        if data[column].isna().mean() > proportion:
            data.drop(columns=column, inplace=True)
    return data

# Replaces a specified value in a column with a desired new value
# Parameters: dataframe, column name, old value, new value
# Returns: dataframe
def replace_value_in_column(data : pd.DataFrame, column : str, old, new) -> pd.DataFrame:
    if data is None:
        return None
    data[column] = data[column].replace(old, new)
    return data