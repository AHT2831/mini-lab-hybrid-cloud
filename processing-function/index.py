import json

def handler(event, context):
    """
    Processing Function
    应用文档中的业务规则
    """
    print("Processing Function triggered")
    
    try:
        if isinstance(event, str):
            event_data = json.loads(event)
        else:
            event_data = event
        
        submission_id = event_data.get('submission_id')
        submission_data = event_data.get('submission', {})
        
        if not submission_id:
            return {
                'statusCode': 400,
                'body': json.dumps({'error': 'Missing submission_id'})
            }
        
        # 应用文档中的业务规则
        title = submission_data.get('title', '').strip()
        description = submission_data.get('description', '').strip()
        image_filename = submission_data.get('image_filename', '').strip()
        
        # 规则1: 检查必填字段 (INCOMPLETE - 最高优先级)
        if not title or not description or not image_filename:
            result = {
                'submission_id': submission_id,
                'status': 'INCOMPLETE',
                'note': 'One or more required fields are missing'
            }
        
        # 规则2: 检查描述长度
        elif len(description) < 30:
            result = {
                'submission_id': submission_id,
                'status': 'NEEDS REVISION',
                'note': 'Description must be at least 30 characters long'
            }
        
        # 规则3: 检查文件后缀
        elif not image_filename.lower().endswith(('.jpg', '.jpeg', '.png')):
            result = {
                'submission_id': submission_id,
                'status': 'NEEDS REVISION',
                'note': 'Image filename must end with .jpg, .jpeg, or .png'
            }
        
        # 所有检查通过
        else:
            result = {
                'submission_id': submission_id,
                'status': 'READY',
                'note': 'All checks passed. The poster is ready for use.'
            }
        
        print(f"Processing result: {result}")
        
        return {
            'statusCode': 200,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps(result)
        }
        
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps({'error': f'Processing failed: {str(e)}'})
        }

# 测试代码
if __name__ == '__main__':
    test_event = {
        'submission_id': 123,
        'submission': {
            'title': 'Test Event',
            'description': 'A description that is long enough',
            'image_filename': 'poster.jpg'
        }
    }
    result = handler(test_event, None)
    print(json.dumps(result, indent=2))
