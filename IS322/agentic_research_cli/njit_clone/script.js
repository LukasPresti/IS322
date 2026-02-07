const carouselItems = document.querySelector('.carousel-items');
const carouselItemWidth = document.querySelector('.carousel-item').offsetWidth;
const prevButton = document.querySelector('.carousel-controls button:first-child');
const nextButton = document.querySelector('.carousel-controls button:last-child');

let currentPosition = 0;

nextButton.addEventListener('click', () => {
    currentPosition -= carouselItemWidth;
    if (currentPosition < -carouselItems.offsetWidth + carouselItemWidth) {
        currentPosition = 0;
    }
    carouselItems.style.transform = `translateX(${currentPosition}px)`;
});

prevButton.addEventListener('click', () => {
    currentPosition += carouselItemWidth;
    if (currentPosition > 0) {
        currentPosition = -carouselItems.offsetWidth + carouselItemWidth;
    }
    carouselItems.style.transform = `translateX(${currentPosition}px)`;
});
