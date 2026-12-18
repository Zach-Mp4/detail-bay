from app import create_app
import os
app = create_app()

if __name__ == "__main__":
    from app.reports import start_scheduler
    start_scheduler(app)

    if os.environ.get("FLASK_DEBUG") == "1":
        app.run(debug=True)
    else:
        from waitress import serve
        serve(app, host="0.0.0.0", port=8000)