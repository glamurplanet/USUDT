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
