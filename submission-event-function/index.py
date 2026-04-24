import json

def handler(event, context):
    """
    Submission Event Function
    触发处理流程
    """
    print("Submission Event Function triggered")
    print(f"Event: {json.dumps(event, indent=2)}")
    
    try:
        if isinstance(event, str):
            event_data = json.loads(event)
        else:
            event_data = event
        
        submission_id = event_data.get('submission_id')
        
        if not submission_id:
            return {
                'statusCode': 400,
                'body': json.dumps({'error': 'Missing submission_id'})
            }
        
        print(f"Processing submission event: {submission_id}")
        
        return {
            'statusCode': 200,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps({
                'message': 'Event processed successfully',
                'submission_id': submission_id,
                'next_step': 'Call Processing Function'
            })
        }
        
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps({'error': f'Event processing failed: {str(e)}'})
        }

# 测试代码
if __name__ == '__main__':
    test_event = {
        'submission_id': 123,
        'action': 'process'
    }
    result = handler(test_event, None)
    print(json.dumps(result, indent=2))
