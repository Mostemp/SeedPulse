from app import create_app

if __name__ == '__main__':
    print("Initializing Flask App and connecting to Supabase...")
    app = create_app()
    print("Success! Database connection verified and tables populated.")
