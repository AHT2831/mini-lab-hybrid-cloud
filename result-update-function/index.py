import json

def handler(event, context):
    """
    Result Update Function
    更新处理结果
    """
    print("Result Update Function triggered")
    
    try:
        if isinstance(event, str):
            event_data = json.loads(event)
        else:
            event_data = event
        
        submission_id = event_data.get('submission_id')
        status = event_data.get('status')
        note = event_data.get('note', '')
        
        if not submission_id or not status:
            return {
                'statusCode': 400,
                'body': json.dumps({'error': 'Missing required fields'})
            }
        
        print(f"Updating submission {submission_id} to status: {status}")
        print(f"Note: {note}")
        
        return {
            'statusCode': 200,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps({
                'message': 'Update processed successfully',
                'submission_id': submission_id,
                'status': status,
                'note': note
            })
        }
        
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps({'error': f'Update failed: {str(e)}'})
        }

# 测试代码
if __name__ == '__main__':
    test_event = {
        'submission_id': 123,
        'status': 'READY',
        'note': 'All checks passed'
    }
    result = handler(test_event, None)
    print(json.dumps(result, indent=2))
