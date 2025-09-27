MODEL (
  name covid_demo.daily_summary,
  kind INCREMENTAL_BY_TIME_RANGE (
    time_column timestamp
  ),
  start '2020-01-01',
  grain (date, data_level, state)
);

/* Create daily summary combining US total and state-level data */
SELECT
  us.date,
  us.timestamp,
  'US_TOTAL' AS data_level,
  NULL::TEXT AS state,
  us.positive AS us_total_positive,
  us.negative AS us_total_negative,
  us.death AS us_total_death,
  us.recovered AS us_total_recovered,
  us.hospitalizedCurrently AS us_total_hospitalized,
  us.positiveIncrease AS us_total_positive_increase,
  us.deathIncrease AS us_total_death_increase,
  us.totalTestResults AS us_total_test_results
FROM covid_demo.us_daily_raw AS us
WHERE
  us.timestamp BETWEEN @start_date AND @end_date
UNION ALL
SELECT
  st.date,
  st.timestamp,
  'STATE_LEVEL' AS data_level,
  st.state,
  st.positive AS us_total_positive,
  st.negative AS us_total_negative,
  st.death AS us_total_death,
  st.recovered AS us_total_recovered,
  st.hospitalizedCurrently AS us_total_hospitalized,
  st.positiveIncrease AS us_total_positive_increase,
  st.deathIncrease AS us_total_death_increase,
  NULL::BIGINT AS us_total_test_results
FROM covid_demo.states_daily_raw AS st
WHERE
  st.timestamp BETWEEN @start_date AND @end_date