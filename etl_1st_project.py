import mysql.connector

conn = mysql.connector.connect(host='database-1.codzmntflx6t.ap-northeast-1.rds.amazonaws.com',user='admin',password='911Pentagon')

import pandas as pd

delivery = pd.read_sql_query('SELECT * FROM delivery',conn)
player = pd.read_sql_query('SELECT * FROM player',conn)
player_captain = pd.read_sql_query('SELECT * FROM player_captain',conn)

temp_df = player.merge(player_captain,on='Player_Id')[['Player_Name','Match_Id','Is_Captain']]

temp_df.head(1)

delivery = delivery.merge(temp_df, left_on=['ID','batter'],right_on=['Match_Id','Player_Name'],how='left').fillna(0)

delivery

runs = delivery.groupby(['ID','batter'])['batsman_run'].sum().reset_index()
balls = delivery.groupby(['ID','batter'])['batsman_run'].count().reset_index()

runs

fours = delivery.query('batsman_run == 4').groupby(['ID','batter'])['batsman_run'].count().reset_index()
sixes = delivery.query('batsman_run == 6').groupby(['ID','batter'])['batsman_run'].count().reset_index()

final_df = runs.merge(balls,on=['ID','batter'],suffixes=('_runs','_balls')).merge(fours,on=['ID','batter'],how='left').merge(sixes,on=['ID','batter'],how='left')

final_df.fillna(0,inplace=True)

final_df.rename(columns={
    'batsman_run_runs':'runs',
    'batsman_run_balls':'balls',
    'batsman_run_x':'fours',
    'batsman_run_y':'sixes'
},inplace=True)

final_df['sr'] = round((final_df['runs']/final_df['balls'])*100,2)

final_df.drop(columns=['balls'],inplace=True)

final_df = final_df.merge(temp_df,left_on=['ID','batter'],right_on=['Match_Id','Player_Name'],how='left').drop(columns=['Player_Name','Match_Id']).fillna(0)

final_df = final_df.merge(balls,on=['ID','batter']).rename(columns={'batsman_run':'balls'})

final_df

def dream11(row):
  score = 0

  score = score + row['runs'] + row['fours'] + 2*row['sixes']

  if row['runs'] >= 100:
    score = score + 16
  elif row['runs'] >= 50 and row['runs'] < 100:
    score = score + 8
  elif row['runs'] >= 30 and row['runs'] < 50:
    score = score + 4
  elif row['runs'] == 0:
    score = score - 2

  if row['balls'] >= 10:
    if row['sr'] > 170:
      score = score + 6
    elif row['sr'] > 150 and row['sr'] <= 170:
      score = score + 4
    elif row['sr'] > 130 and row['sr'] <= 150:
      score = score + 2
    elif row['sr'] > 60 and row['sr'] <= 70:
      score = score - 2
    elif row['sr'] > 50 and row['sr'] <= 60:
      score = score - 4
    elif row['sr'] <= 50:
      score = score - 6
    else:
      pass

  if row['Is_Captain'] == 1:
    score = score*2


  return score

final_df['score'] = final_df.apply(dream11,axis=1)

export_df = final_df.sort_values('score',ascending=False)[['ID','batter','score']]

export_df


