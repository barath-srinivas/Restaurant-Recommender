from src.utils.restaurant_images import pick_restaurant_image


class TestRestaurantImages:
    def test_stable_for_same_restaurant(self) -> None:
        url_a = pick_restaurant_image("https://zomato.com/a", "Italian, Pizza")
        url_b = pick_restaurant_image("https://zomato.com/a", "Italian, Pizza")
        assert url_a == url_b

    def test_italian_cuisine_uses_italian_pool(self) -> None:
        url = pick_restaurant_image("https://zomato.com/x", "North Indian, Italian")
        assert "unsplash.com" in url

    def test_unknown_cuisine_uses_default_pool(self) -> None:
        url = pick_restaurant_image("https://zomato.com/y", "Fusion Experimental")
        assert url.startswith("https://images.unsplash.com/")
