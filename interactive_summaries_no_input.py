import plotly.express as px
import pandas as pd
import dash
from dash import dcc,html,dash_table, callback
from dash.dependencies import Input, Output, State
import statistics

app = dash.Dash(__name__)

better_stocks = 0
non_stock_years = [[],[],[],[]]

def generateData(balance, withdrawal):
    duration = 25
    ror = {}
    first_starting_year = 1932
    last_starting_year = 2023

    asset_allocations = {
        "f_1" : ["f",1],
        "f_.6" : ["f",.6],
        "v_1" : ["v",1],
        "v_.6" : ["v",.6]
    }

    df = pd.read_csv('https://raw.githubusercontent.com/schne152/financeresearch/refs/heads/main/stocksbondsinflation.csv')

    for index, row in df.iterrows():
        if row["Year"] >= 1932:
            ror[int(row["Year"])] = [float(row["S&P 500 (includes dividends)"].replace("%","")),float(row["US T. Bond (10-year)"].replace("%","")),float(row["Inflation Rate"].replace("%",""))]
    data_sets = []
    last_starting_year = last_starting_year - duration + 1
    for aa_i, (aa_k,aa_v) in enumerate(asset_allocations.items()):
        failure_count = 0

        total_failure_count = 0
        dict_data = {}
        dict_data["Years"] = list(range(1,duration+1))
        dict_data["avg_withdrawal"] = [0]*duration
        
        dict_data["avg"] = [0]*duration
        year = 1932
        while year <= last_starting_year:

            year_s = year
            year_e = year + duration - 1
            s_balance = int(balance)
            e_balance = 0
            total_withdrawal = 0
            living_withdrawal = s_balance*float(withdrawal)/100

            s_p = aa_v[1]
            b_p = 1-s_p
            s_p_r = aa_v[1]/(duration-1)

            s_data = []
            count = 0
            while year_s <= year_e:
                s_r = ror[year_s][0]/100*s_balance*s_p
                b_r = ror[year_s][1]/100*s_balance*b_p
                e_balance = s_balance + s_r + b_r - living_withdrawal
                total_withdrawal = living_withdrawal
                dict_data["avg_withdrawal"][count] += total_withdrawal
                dict_data["avg"][count] += e_balance

                s_data.append(e_balance)
                s_balance = e_balance
                living_withdrawal = living_withdrawal + (living_withdrawal*ror[year_s][2]/100)
                if aa_v[0] == "v":
                    s_p -= s_p_r
                    b_p = 1-s_p
                count += 1
                year_s += 1
            if e_balance < total_withdrawal:
                failure_count += 1
            total_failure_count += 1
            dict_data[year] = s_data
            year += 1
        failure_rate = failure_count/total_failure_count
        #avg withdrawal
        for index, value in enumerate(dict_data["avg_withdrawal"]):
            dict_data["avg_withdrawal"][index] = value/(last_starting_year-first_starting_year+1)
        #avg
        for index, value in enumerate(dict_data["avg"]):
            dict_data["avg"][index] = value/(last_starting_year-first_starting_year+1)
        avg_end_b = []
        for key, val in dict_data.items():
            if key != "Years" and key != "avg_withdrawal" and key != "avg":
                avg_end_b.append(val[-1])
        data_sets.append([aa_v,dict_data,[failure_count,total_failure_count,sum(avg_end_b)/len(avg_end_b),sum(dict_data["avg_withdrawal"])/len(dict_data["avg_withdrawal"]),avg_end_b],duration])
    return data_sets

def getHeader(aa, amount):
    if aa == "f":
        if amount == 1:
            return "100% stocks fixed"
        else:
            return "60% stocks fixed"
    else:
        if amount == 1:
            return "100% stocks decreasing"
        else:
            return "60% stocks decreasing"

def generateFigs(data):
    dfs = []

    max_count_aa = [0,0,0,0]
    avg_better = [[],[],[],[]]
    
    avg_better_stocks = []
    for key, val in data[0][1].items():
        if key != "Years" and key != "avg_withdrawal" and key != "avg":
            year_end_balance = []
            for i in range(4):
                year_end_balance.append(data[i][1][key][-1])
            max_count_aa[year_end_balance.index(max(year_end_balance))] += 1
            if year_end_balance.index(max(year_end_balance)) != 0:
                avg_better[year_end_balance.index(max(year_end_balance))].append((year_end_balance[0] - max(year_end_balance))/year_end_balance[0]*-1)
                non_stock_years[year_end_balance.index(max(year_end_balance))].append(key)
            else:  
                year_end_balance.sort(reverse=True)
                avg_better_stocks.append((year_end_balance[1]-year_end_balance[0])/year_end_balance[1]*-1)
 
    global better_stocks
    better_stocks = statistics.mean(avg_better_stocks)
    print(avg_better_stocks)
    scenario_count = sum(max_count_aa)
    for i in range(0, len(avg_better)):
        if i != 0 and i != 3:
            print(avg_better[i])
            avg_better[i] = statistics.mean(avg_better[i])
        max_count_aa[i] = max_count_aa[i]/scenario_count

  
    performance_summary = {
        "": ["Percent largest ending balance","Ending balance average percent larger than 100% stocks fixed"],
        "100% stocks fixed": [format(max_count_aa[0],'.2%'),"na/"],
        "60% stocks fixed": [format(max_count_aa[1],'.2%'),format(avg_better[1],'.2%')],
        "100% stocks decreasing": [format(max_count_aa[2],'.2%'),format(avg_better[2],'.2%')],
        "60% stocks decreasing": [format(max_count_aa[3],'.2%'), "n/a"],
    }

    p_df = pd.DataFrame(performance_summary)
    dfs.append(p_df)


    summary = {
        " ": ["Failure rate"],
        "100% stocks fixed": [],
        "60% stocks fixed": [],
        "100% stocks decreasing": [],
        "60% stocks decreasing": [],
    }
    for i,v in enumerate(data):
        if i % 8 == 0:
            summary["100% stocks fixed"].append(format(v[2][0]/v[2][1],'.2%'))
        elif i % 8 == 1:
            summary["60% stocks fixed"].append(format(v[2][0]/v[2][1],'.2%'))
        elif i % 8 == 2:
            summary["100% stocks decreasing"].append(format(v[2][0]/v[2][1],'.2%'))
        else:
            summary["60% stocks decreasing"].append(format(v[2][0]/v[2][1],'.2%'))

    print(summary)
    s_df = pd.DataFrame(summary)

    dfs.append(s_df)

    for item in data:
        df = pd.DataFrame(item[1])
        dfm = df.melt(id_vars='Years', var_name='Year', value_name='Amount')
        fig = px.line(dfm, x='Years', y='Amount', color='Year', title=str(getHeader(item[0][0],item[0][1]))+" | fails: " + str(item[2][0]) + ", total scenarios: " + str(item[2][1]) + ", failure rate: " + format(item[2][0]/item[2][1],'.2%') + " | average ending balance: " + '${:,.2f}'.format(item[2][2])+", median ending balance: " + '${:,.2f}'.format(statistics.median(item[2][4])))
        dfs.append(fig)

    return dfs

app.layout = html.Div([

    html.H1('Do bonds give us a sense of false security?'),
    html.Div([
        html.P("You may have heard of the 4% rule. It basically states that you can withdraw 4% of your portfolio throughout retirement without running out of money. In this tool it’s 4% of your starting balance tracking with inflation. For example, if $1,000,000 is your starting balance and 4% is your annual withdrawal percentage, you would withdraw $40,000 the first year. Each successive year you would withdraw $40,0000 adjusted for inflation NOT 4% of each successive years’ balance."),
        html.P("But what should our asset allocation be throughout retirement? 100% stock? 60% stock, 40% bonds? Should you gradually reduce your stock holdings over time? This tool shows you 4 different asset allocations."),
        html.Ul([
            html.Li("100% stock"),
            html.Li("60% stock, 40% bonds"),
            html.Li("100% stock decreasing to 0% stock by the final year. Bonds increase by the amount stock decreases."),
            html.Li("60% stock, 40% bonds decreasing stock to 0% by the final year. Bonds increase by the amount stock decreases.")
        ]),
        html.P("You may be surprised which does the best…"),
        html.P(
            [
                "This tool uses historical data from NYU: ",
                html.A("https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histretSP.html", href='https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histretSP.html', target="_blank")
            ]
        ),
    ]),
    # html.Div(dcc.Input(id='balance', type='text', placeholder="Starting balance")),
    # html.Div(dcc.Input(id='withdrawal', type='text', placeholder="Annual withdrawal %")),
    html.P("This analysis uses a starting value of $1,000,000 and an initial withdrawal rate of 4%."),
    html.Button('Run Analysis', id='button', n_clicks=0),
    html.Div(id='dd-output-container')
])


@callback(
    Output('dd-output-container', 'children'),
    Input('button', 'n_clicks'),
    # State('balance', 'value'),
    # State('withdrawal', 'value'),
    prevent_initial_call=True
)


def update_output(n_clicks):
    figs = generateFigs(
        generateData(1000000,4)
        )
    output = []
    
    for i, v in enumerate(figs):
        if i == 0:
            output.append(
                dash_table.DataTable(
                    data = v.to_dict('records'),
                    style_cell={'textAlign': 'left'}
                )
            )
            f6i = list(map(str, non_stock_years[1]))
            v1i = list(map(str, non_stock_years[2]))
            f6 = ', '.join(f6i)
            v1 = ', '.join(v1i)
            output.append(
                html.P("60% stocks fixed had the largest ending balance these years: " + f6)
            )
            output.append(
                html.P("100% stocks decreasing had the largest ending balance these years: " + v1)
            )
            output.append(
                html.P("100% stocks fixed performed on average " + format(better_stocks,'.2%') + " better than the next best asset allocation")
            )   
            
        elif i == 1:
            output.append(
                dash_table.DataTable(v.to_dict('records'),style_cell={'textAlign': 'left'})
            )
            output.append(
                html.P("The values in the table represent the failure rate of each asset allocation. Failure means your balance falls below $0 before the end of the duration.")
            )
            output.append(
                html.P("So if bonds increase the failure rate and stocks have a significantly better upside, why hold bonds?")
            )
        else:
            output.append(
                    dcc.Graph(
                    id='graph-'+str(i),
                    figure=v
                ),
            )
    return output

if __name__ == '__main__':
    app.run_server(debug=True)