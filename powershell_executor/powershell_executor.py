from graph.nodes import compiled_agent


while True:
    request = input()
    for x in compiled_agent.stream(input={'request':request, 'history': '', 'generated_command': ''}):
        print(x)