from processpdf_agent.utils import extract_json


tests = [
    '{"title":"Test","steps":[]}',
    "{'title': 'Test', 'steps': []}",
    '```json\n{"title":"Test","steps":[]}\n```',
    'Here is the result:\n{"title":"Test","steps":[]}\nDone.',
]


for i, text in enumerate(tests, 1):

    print(f"\nTest {i}:")
    print("Input:", text)

    try:
        result = extract_json(text)
        print("SUCCESS:", result)

    except Exception as e:
        print("FAILED:", e)