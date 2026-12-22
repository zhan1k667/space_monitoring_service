import pandas as pd
from monitoring.analysis import analyze,find_outliers,summary,create_charts

def frame():
    return pd.DataFrame({"event_date":["2025-01-01","2025-01-02","2025-01-03","2025-01-04"],
      "record_key":["a","b","c","d"],"name":["A","B","C","D"],
      "diameter_max_km":[1.0,1.1,1.2,100.0],"miss_distance_km":[100,200,300,400],
      "flag":[0,1,0,0]})
def test_analysis_adds_month(): assert "month" in analyze(frame())
def test_analysis_adds_rolling_average(): assert "diameter_avg_3" in analyze(frame())
def test_monthly_count(): assert analyze(frame()).iloc[0]["monthly_count"]==4
def test_outlier_found(): assert len(find_outliers(frame()))==1
def test_empty_outliers(): assert find_outliers(frame().iloc[:0]).empty
def test_summary_count(): assert "Всего записей: 4" in summary(frame())
def test_empty_summary(): assert "Данных пока нет" in summary(pd.DataFrame())
def test_three_charts(tmp_path):
    paths=create_charts(frame(),tmp_path)
    assert len(paths)==3 and all(p.exists() for p in paths)
