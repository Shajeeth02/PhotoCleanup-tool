from imagededup.methods import CNN
from imagededup.utils import plot_duplicates

# Provide the path to your image directory
images_dir = 'images'  # Change to your image folder

# Create a CNN model object
cnn = CNN()

# Find duplicate images (set threshold as needed, default is 0.9)
duplicates = cnn.find_duplicates(image_dir=images_dir,
                                min_similarity_threshold=0.9,
                                scores=True)

# Print out duplicates with similarity scores
for image, dup_list in duplicates.items():
    print(f'Duplicates for {image}:')
    for dup_img, similarity in dup_list:
        print(f'   {dup_img} (Similarity: {similarity:.3f})')
    print()

# Optionally, plot duplicates for a particular image
# plot_duplicates(image_dir=images_dir, duplicate_map=duplicates, filename='image01.jpg')