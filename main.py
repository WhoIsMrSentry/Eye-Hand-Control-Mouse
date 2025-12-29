import sys

def main():
    mode = None
    if len(sys.argv) > 1:
        mode = sys.argv[1].lower()

    if mode in (None, 'menu'):
        print("Choose mode: \n 1) eye\n 2) hand\nRun: python main.py eye")
        return

    if mode == 'eye':
        try:
            from src.eye import start_gui
            start_gui()
        except Exception as e:
            print("Failed to start eye module:", e)
    elif mode == 'hand':
        try:
            from src.hand import start as start_hand
            start_hand()
        except Exception as e:
            print("Failed to start hand module:", e)
    else:
        print('Unknown mode:', mode)

if __name__ == '__main__':
    main()
