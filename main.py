from plate_recognition import extract_plate_number
from toll_deduction import check_and_deduct

def main():
    print("🚘 Starting Smart Toll System...")
    plate_number = extract_plate_number("img1.png")
    print(check_and_deduct(plate_number))

if __name__ == "__main__":
    main()
