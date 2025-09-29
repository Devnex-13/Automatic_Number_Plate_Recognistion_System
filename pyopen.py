import torch
model = torch.load('C:\Users\poted\Downloads\best_license_plate_model.pt')
model.eval()

# Print model architecture
print(model)