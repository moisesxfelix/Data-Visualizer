import helperfunctions.data as data

filename = 'datasets/bakery_sales_dataset.csv'

#Load in dataset
df = data.load_csv(filename)

#Get dataframe information: column names/types
df.info()

#Get first 5 rows
print(df.head())

#Observe total number of missing values
print(data.count_total_na(df))

#Attempt to fill in median of a column of string type
data.fill_na_median(df, 'Festival')

df.info()

#Drop colums that have a majority of mising values, default is 0.50
data.drop_excessive_na_columns(df)

#Check columns dropped
df.info()