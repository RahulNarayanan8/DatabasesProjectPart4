import psycopg2
import uuid
from datetime import date
import json
import pandas as pd
from ml_training import inference


def get_user_given_information(json_file_name):
    #takes in file name (json file) and returns the key 
    df = pd.read_csv("dataset/alibaba_ml_dataset.csv")
    with open(json_file_name, "r") as f:
        data_dict = json.load(f)


    starter_ssn = data_dict["starter_ssn"]
    run_location = data_dict["run_location"]
    cluster_id = data_dict["cluster_id"]
    contract_id = data_dict["contract_id"]


    assert starter_ssn!=""
    assert run_location!=""
    assert cluster_id!="" or contract_id!=""


    ml_fields = ["cpu_usage", "gpu_wrk_util", "avg_mem", "max_mem", "avg_gpu_wrk_mem", "max_gpu_wrk_mem", "read", "write", "read_count", "write_count"]
    ml_information = []
    for field in ml_fields:
        if data_dict.get(field, "") != "":
            ml_information.append(float(data_dict[field]))
        else:
            ml_information.append(float(df[field].mean()))

    db_information = [starter_ssn, run_location, cluster_id, contract_id]

    return db_information, ml_information

def execute_db_operations():
    DB_CONFIG = {
        "host": "localhost",
        "port": 5432,
        "dbname": "compute_project_dbs",
        "user": "rahulnarayanan",
        "password": "testpassword123"
    }

    db_information, ml_information = get_user_given_information("input.json")

    starter_ssn, run_location, cluster_id, contract_id = db_information

    pkl_file = "runtime_prediction_model.pkl"

    predicted_runtime = inference(ml_information, pkl_file)

    #definitely a more sophisticated and correct way to calculate the predicted_cost and the power_used
    #but this is a simple way. For example, you can get the cost and power user per second for different GPU and CPU types
    #and use that to get the cost and power more accurately.
    predicted_cost = 0.00016*predicted_runtime
    power_used = 0.45*predicted_runtime


    if predicted_cost > 500:
        print("Anomalistic price of $" + str(predicted_cost) + " . Exercise caution before launching such expensive runs in future.")


    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()

    run_id = str(uuid.uuid4())
    log_id = str(uuid.uuid4())


    cur.execute("""
        INSERT INTO UsageLog (LogID)
        VALUES (%s)
    """, (log_id,))


    cur.execute("""
        INSERT INTO Run (
            RunID, Duration, RunCost, DateStarted,
            Status, PowerUsed, StarterSSN, LogID
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        run_id,
        predicted_runtime,
        predicted_cost,
        date.today(),
        "COMPLETED",
        power_used,
        starter_ssn,
        log_id
    ))

    if run_location == "cluster":
        cur.execute("""
            INSERT INTO ClusterRun (RunID, ClusterID)
            VALUES (%s, %s)
        """, (run_id, cluster_id))

    elif run_location == "cloud":
        cur.execute("""
            INSERT INTO CloudRun (RunID, ContractID)
            VALUES (%s, %s)
        """, (run_id, contract_id))




    conn.commit()
    cur.close()
    conn.close()

    print("Run successfully logged:", run_id)


