import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error

import pickle


def train_ml():
    alibaba_df = pd.read_csv("dataset/alibaba_ml_dataset.csv")

    #feature selection
    X = alibaba_df[["cpu_usage", "gpu_wrk_util", "avg_mem", "max_mem", "avg_gpu_wrk_mem", "max_gpu_wrk_mem", "read", "write", "read_count", "write_count"]]
    y = alibaba_df["runtime"]

    #train test splitting (20% test, 80% train)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    #fitting model to training data
    model = RandomForestRegressor()
    model.fit(X_train, y_train)

    #generating predictions on test set
    preds = model.predict(X_test)

    #computing metrics
    mse = mean_squared_error(y_test, preds)
    rmse = np.sqrt(mse)
    r2 = r2_score(y_test, preds)
    mae = mean_absolute_error(y_test, preds)

    print("MSE: " + str(mse))
    print("RMSE: " + str(rmse))
    print("R squared: " + str(r2))
    print("Mean Abs Error: " + str(mae))


    #save the model with pickle
    with open("runtime_prediction_model.pkl", 'wb') as f:
        pickle.dump(model, f)

def inference(params, model_file):
    with open(model_file, "rb") as f:
        model = pickle.load(f)

    to_df = {}
    cols = ["cpu_usage", "gpu_wrk_util", "avg_mem", "max_mem", "avg_gpu_wrk_mem", "max_gpu_wrk_mem", "read", "write", "read_count", "write_count"]
    for i in range(len(params)):
        to_df[cols[i]] = [params[i]]

    df_row = pd.DataFrame.from_dict(to_df)

    return float(model.predict(df_row))
    



