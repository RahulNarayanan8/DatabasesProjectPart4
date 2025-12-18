import pandas as pd
import numpy as np

from ml_training import train_ml
from db_connect import execute_db_operations


def retrain():
    print("Running random forest model on updated file: dataset/alibaba_ml_dataset.csv ")
    train_ml()
    print("Model file available at runtime_prediction_model.pkl")

def workflow():
    print("Executing db operations from input information in input.json")
    execute_db_operations()
    print("Completed. Information available in analytics dashboard")
