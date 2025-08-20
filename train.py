"""
SafeLens Custom Model Training Script

This script automates the process of training a custom YOLOv8 model for
violence detection using the prepared dataset.
"""

import torch
from ultralytics import YOLO
import logging
import os

# --- Configuration ---
DATASET_CONFIG_PATH = 'dataset/data.yaml'
BASE_MODEL = 'yolov8n.pt'  # Start with the nano model, can be changed to yolov8s.pt, etc.
EPOCHS = 50  # Number of training cycles. Increase for better accuracy, but longer training time.
IMAGE_SIZE = 640  # Image size for training.
BATCH_SIZE = 16  # Number of images to process at once. Decrease if you have low VRAM.
PROJECT_NAME = 'SafeLens_Training'
RUN_NAME = 'violence_detection_run_1'

def train_custom_model():
    """Main function to train and save the custom YOLOv8 model."""
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    logger = logging.getLogger(__name__)

    logger.info("--- Starting Custom Model Training for SafeLens ---")

    # 1. Check for GPU
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    logger.info(f"Training device selected: {device.upper()}")
    if device == 'cpu':
        logger.warning("Training on CPU will be very slow. A GPU is highly recommended.")

    # 2. Check if dataset exists
    if not os.path.exists(DATASET_CONFIG_PATH):
        logger.error(f"Dataset configuration file not found at '{DATASET_CONFIG_PATH}'.")
        logger.error("Please ensure you have created the dataset and the 'data.yaml' file.")
        return

    try:
        # 3. Load a pre-trained YOLOv8 model
        logger.info(f"Loading base model: {BASE_MODEL}")
        model = YOLO(BASE_MODEL)

        # 4. Start the training process
        logger.info(f"Starting training for {EPOCHS} epochs...")
        logger.info(f"Dataset: {DATASET_CONFIG_PATH}")
        logger.info(f"Image Size: {IMAGE_SIZE}, Batch Size: {BATCH_SIZE}")

        results = model.train(
            data=DATASET_CONFIG_PATH,
            epochs=EPOCHS,
            imgsz=IMAGE_SIZE,
            batch=BATCH_SIZE,
            project=PROJECT_NAME,
            name=RUN_NAME,
            device=device,
            exist_ok=True  # Overwrite previous runs if they exist
        )

        logger.info("--- Training Finished ---")

        # 5. Find and save the best model
        # The best model is saved by default in the 'runs/train/<run_name>/weights' directory
        best_model_path = os.path.join(results.save_dir, 'weights', 'best.pt')
        logger.info(f"Best model saved at: {best_model_path}")

        # Copy the best model to a more accessible location
        if not os.path.exists('models'):
            os.makedirs('models')
        
        final_model_path = os.path.join('models', 'violence_detection_custom.pt')
        os.rename(best_model_path, final_model_path)

        logger.info(f"Successfully moved best model to: {final_model_path}")
        logger.info("\n*** Custom Model Training Complete! ***")
        logger.info("To use your new model, update 'CUSTOM_MODEL_PATH' in 'config.py'.")

    except Exception as e:
        logger.error(f"An error occurred during training: {e}")
        logger.error("Please check your dataset, paths, and dependencies.")

if __name__ == '__main__':
    train_custom_model()
