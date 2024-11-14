import pandas as pd
import requests
import time
from datetime import datetime


def resultYearTrimester(query_term):
    sites = 'www.publico.pt,publico.pt,www.rtp.pt,rtp.pt,sicnoticias.pt,www.jn.pt,jn.pt' # ,www.min-saude.pt,www.dgs.pt' # 9 sites, some are kinda the same one but with different url

    results = []
    counts = []

    trimesters = [ # search by trimester
        ("0101", "0331"),  # first trimester - january until march
        ("0401", "0630"),  # second trimester - april until june
        ("0701", "0930"),  # third trimester - july until september
        ("1001", "1231")   # fourth lingtrimester - october until december
    ]

    for i in range(2000, 2003):
        # data = [int(f"{i}0101"), int(f"{i}1231")]
        for idx, (start, end) in enumerate(trimesters, 1):  # loop por trimesters
            # start and end of trimester
            dataStart = int(f"{i}{start}")
            print(dataStart)
            dataEnd = int(f"{i}{end}")
            print(dataEnd)

            yearTrimestre = f"{i}_T{idx}"


            site= f"https://arquivo.pt/textsearch?q={query_term}&prettyPrint=false&from={dataStart}&to={dataEnd}&siteSearch={sites}"
            
            try:
                content = requests.get(site).json()

                responseItems = content['response_items']
                count = len(responseItems)

                if responseItems: # deal with random 0 instead of dicitionaries because of api bugs
                    for item in responseItems:
                        timestamp = item['tstamp']

                        details = {
                            'title' : item['title'],
                            'yearTrimestre' : yearTrimestre,
                            'url' : item['linkToNoFrame'],
                            'count' : count
                        }

                        countInfo = {
                            'yearTrimestre' : yearTrimestre,
                            'count' : count
                        }
                    
                    results.append(details)
                    counts.append(countInfo)
                    print(f"{query_term}, {i} T{idx}, ok", end=" | \n")
                else:
                    counts.append({'yearTrimestre' : yearTrimestre, 'count' : 0})
                    print(f"{query_term}, {i} T{idx}, no results", end=" | \n")
            except Exception as e:
                    # if error, wait 60 seconds
                    print(f"Error trimester {idx} from {i} to {query_term}: {e}. Waiting 60 seconds...")
                    time.sleep(60)  # wait 60 seconds

                    try:
                        content = requests.get(site).json()

                        responseItems = content['response_items']
                        count = len(responseItems)

                        if responseItems: # deal with random 0 instead of dicitionaries because of api bugs

                            for item in responseItems:
                                timestamp = item['tstamp']

                                details = {
                                    'title' : item['title'],
                                    'yearTrimestre' : yearTrimestre,
                                    'url' : item['linkToNoFrame']
                                }

                                countInfo = {
                                    'yearTrimestre' : yearTrimestre,
                                    'count' : count
                                }
                            
                            results.append(details)
                            counts.append(countInfo)
                            print(f"{query_term}, {i} T{idx}, ok", end=" | \n")
                        else:
                            counts.append({'yearTrimestre' : yearTrimestre, 'count' : 0})
                            print(f"{query_term}, {i} T{idx}, no results", end=" | \n")
                    except Exception as e:
                        print(f"New error trimester {idx} from {i} to {query_term}: {e}")
                        results.append(None)
                        counts.append(None)

    return results, counts

yearsTrimestres = []
for i in range(2000, 2003):
    for t in range(1, 5):
        yearsTrimestres.append(f"{i}_T{t}")

dfc = pd.DataFrame({"yearTrimestersC": yearsTrimestres}) # csv counting terms

query_terms = ["vacina", "obesidade", "diabetes"]
for term in query_terms:
    results, counts = resultYearTrimester(term)
    print(results)

    countDict = {c['yearTrimestre']: c['count'] for c in counts}
    
    dfc[term] = dfc['yearTrimestersC'].map(countDict) # .fillna(0).astype(int)
    print("term\n")

dfc

# export to csv
dfc.to_csv('resultsGetHealthFromArquivoPt.csv', index=False)