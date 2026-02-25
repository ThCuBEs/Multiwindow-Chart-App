from channels.layers import get_channel_layer

async def celery_send_result(params, task_id, action, data):
    print('celery send result')
    print(f'trying to send data task_id: {task_id}')
    websocket_id = params.get('websocket_id')
    window_number = params.get('window_number')
    interval = params.get('chart_interval')

    payload = {
        'action': action,
        'task_id': task_id,
        'window_number': window_number,
        'interval': interval,
        'data': data,
        'status': 'ok'
    }

    print(f'celery send result websocketid:  {websocket_id}')

    channel_layer = get_channel_layer()
    await channel_layer.group_send(
        websocket_id,
        {
            'type': 'handle_broadcast_frontend',
            'payload': payload
        }
    )