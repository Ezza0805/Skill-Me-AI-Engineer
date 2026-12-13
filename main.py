from tools import lookup_order_status
from config import client
from google.genai import types

available_tools = {
    "lookup_order_status": lookup_order_status
}

MODEL = "gemini-3.5-flash-lite"

lookup_order_declaration = types.FunctionDeclaration(
    name="lookup_order_status",
    description="Get the status of a customer order.",
    parameters_json_schema={
        "type": "object",
        "properties": {
            "order_id": {
                "type": "string",
                "description": "The unique order ID"
            }
        },
        "required": ["order_id"]
    }
)

order_tool = types.Tool(
    function_declarations=[lookup_order_declaration]
)

def askllm(prompt):
    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                tools=[order_tool],
            )
        )

        if not response.function_calls:
            return response.text

        if response.function_calls:
            call = response.function_calls[0]

            function_to_call = available_tools.get(call.name)

            if not function_to_call:
                return "Tool not found."

            result = function_to_call(**call.args)

            function_response = types.Part.from_function_response(
                name=call.name,
                response={"result": result}
            )

            final_response = client.models.generate_content(
                model=MODEL,
                contents=[
                    types.Content(role="user", parts=[types.Part.from_text(text=prompt)]),
                    response.candidates[0].content,
                    types.Content(role="user", parts=[function_response])
                ],
                config=types.GenerateContentConfig(
                    tools=[order_tool]
                )
            )

            return final_response.text

    except Exception as e:
        return f"An error occurred while contacting the AI: {e}"

def main():
    print("=" * 30)
    print("   Check Orders")
    print("=" * 30)

    while True:
        question = input("you: ").strip()

        if question.lower() == "quit":
            print("bye")
            break

        if not question:
            print("please ask some question")
            continue

        print("\nAI: ")
        answer = askllm(question)
        print(answer)
        print()

if __name__ == "__main__":
    main()