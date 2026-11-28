from app.junit_parser import parse_junit_xml


result = parse_junit_xml("sample_results.xml")

print(result)