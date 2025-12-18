## Overview

This is a database application for running compute heavy jobs on clusters or cloud resources.

The application, prompts users with a simple frontend for the necessary information about themselves and the job theyre running, using machine learning computes the predicted runtime, cost, and power used for the job, and updates the underlying database.

From the information in the database, you can the run the following query in order to get analytics-style information about the amount of money and power spent over time by the company using the tool:

```
SELECT
    DATE_TRUNC('month', DateStarted) AS month,
    SUM(RunCost) AS total_cost
FROM Run
GROUP BY month
ORDER BY month;

SELECT
    DATE_TRUNC('month', r.DateStarted) AS month,
    t.TeamName,
    SUM(r.RunCost) AS total_cost
FROM Run r
JOIN Employee e ON r.StarterSSN = e.SSN
JOIN Team t ON e.TeamID = t.TeamID
GROUP BY month, t.TeamName
ORDER BY month, total_cost DESC;
```