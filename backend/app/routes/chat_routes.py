from flask import Blueprint, request, jsonify
from google.cloud import dialogflow_v2 as dialogflow
import uuid

chat_bp = Blueprint("chat", __name__, url_prefix="/api")

PROJECT_ID = "ecommerce-assistant-kskj"
LANGUAGE_CODE = "en"


@chat_bp.route("/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json(silent=True) or {}
        message = data.get("message", "").strip()

        if not message:
            return jsonify({
                "success": False,
                "error": "Message cannot be empty."
            }), 400

        session_id = data.get("session_id") or str(uuid.uuid4())

        session_client = dialogflow.SessionsClient()
        session = session_client.session_path(
            PROJECT_ID, session_id
        )

        text_input = dialogflow.TextInput(
            text=message,
            language_code=LANGUAGE_CODE
        )

        query_input = dialogflow.QueryInput(text=text_input)

        response = session_client.detect_intent(
            request={
                "session": session,
                "query_input": query_input
            }
        )

        result = response.query_result

        return jsonify({
            "success": True,
            "reply": result.fulfillment_text,
            "intent": result.intent.display_name if result.intent else None,
            "session_id": session_id
        })

    except Exception as error:
        print("Dialogflow error:", str(error))
        return jsonify({
            "success": False,
            "error": "Unable to connect to Dialogflow."
        }), 500
