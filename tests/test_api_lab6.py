from datetime import datetime, timezone


def test_report_filters(client):
    payload = {'source_code':'I01','external_id':'lab6-report','signal_code':'S01',
               'observed_at':datetime.now(timezone.utc).isoformat(),'vehicle_count':10}
    assert client.post('/api/measurements', json=payload).status_code == 200
    assert len(client.get('/api/report').json()['objects']) == 5
    assert client.get('/api/report', params={'signal_code':'unknown'}).status_code == 404
    rows = client.get('/api/report', params={'only_with_measurements':True}).json()['objects']
    assert [row['signal'] for row in rows] == ['S01']
    rows = client.get('/api/report', params={'signal_code':'S02','only_with_measurements':True}).json()['objects']
    assert rows == []
    rows = client.get('/api/report', params={'signal_code':'S02'}).json()['objects']
    assert len(rows) == 1 and rows[0]['signal'] == 'S02'


def test_csv_compatibility_and_header(client):
    header = 'source_code;external_id;signal_code;observed_at;vehicle_count'
    line = 'I01;lab6-выгрузка;S01;2026-12-01T10:00:00+03:00;12'
    data = (header+'\n'+line+'\n').encode('cp1251')
    response = client.post('/api/measurements/csv', files={'file':('export.csv',data,'text/csv')})
    assert response.status_code == 200
    assert response.json()['created'] == 1
    response = client.post('/api/measurements/csv', files={'file':('export.csv',data,'text/csv')})
    assert response.json()['duplicate'] == 1
    response = client.post('/api/measurements/csv', files={'file':('bad.csv',b'wrong;header\n1;2','text/csv')})
    assert response.status_code == 400
    comma = (header+'\n'+line.replace('lab6-выгрузка','lab6-utf8')+'\n').replace(';',',').encode('utf-8-sig')
    response = client.post('/api/measurements/csv', files={'file':('export.csv',comma,'text/csv')})
    assert response.json()['created'] == 1
