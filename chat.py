from flask  import Blueprint
from controllers.chat_controller import ask_question, get_chat_history, get_chat_list

chat_bp = Blueprint("chat", __name__)

chat_bp.route("/ask_question",methods = ["POST"])(ask_question)
chat_bp.route("/history", methods=["GET"])(get_chat_history)

chat_bp.route("/list",methods = ["GET"])(get_chat_list)