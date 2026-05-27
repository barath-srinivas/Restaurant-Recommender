import pandas as pd
import pytest

from src.ingestion.preprocessor import (
    assign_budget_tiers,
    extract_city_from_address,
    parse_cost,
    parse_rating,
    preprocess_dataframe,
)


class TestParseRating:
    def test_standard_format(self):
        assert parse_rating("4.1/5") == 4.1

    def test_spaced_format(self):
        assert parse_rating("3.8 /5") == 3.8

    def test_new_or_missing_returns_none(self):
        assert parse_rating("NEW") is None
        assert parse_rating(None) is None

    def test_out_of_range_returns_none(self):
        assert parse_rating("6.0/5") is None


class TestParseCost:
    def test_plain_integer(self):
        assert parse_cost("800") == 800.0

    def test_with_commas(self):
        assert parse_cost("1,200") == 1200.0

    def test_invalid_returns_none(self):
        assert parse_cost("invalid") is None
        assert parse_cost("0") is None


class TestLocation:
    def test_bangalore_from_address(self):
        assert extract_city_from_address("1 Road, Bangalore") == "Bangalore"

    def test_bengaluru_alias(self):
        assert extract_city_from_address("1 Road, Bengaluru") == "Bangalore"


class TestBudgetTiers:
    def test_assigns_three_tiers(self, sample_costs_for_tiers):
        _, _, tiers = assign_budget_tiers(sample_costs_for_tiers)
        assert set(tiers.unique()) == {"low", "medium", "high"}

    def test_flat_costs_all_medium(self):
        flat = pd.Series([500.0] * 5)
        _, _, tiers = assign_budget_tiers(flat)
        assert (tiers == "medium").all()


class TestMakeRestaurantId:
    def test_strips_query_params_from_url(self):
        url = (
            "https://www.zomato.com/bangalore/natures-restaurant-domlur-bangalore"
            "?context=abc123"
        )
        from src.ingestion.preprocessor import make_restaurant_id

        assert make_restaurant_id(url, "Nature's Restaurant", None) == (
            "https://www.zomato.com/bangalore/natures-restaurant-domlur-bangalore"
        )


class TestPreprocessDataframe:
    def test_drops_invalid_rows(self, sample_raw_df):
        result = preprocess_dataframe(sample_raw_df, max_drop_rate=0.5)
        # Drops Gamma (NEW rating) and Delta (invalid cost)
        assert len(result) == 2
        assert "Gamma" not in result["name"].values
        assert "Delta" not in result["name"].values
        assert result["budget_tier"].notna().all()
        assert result["rating"].between(0, 5).all()
        assert (result["cost"] > 0).all()

    def test_bengaluru_normalized_to_bangalore(self, sample_raw_df):
        result = preprocess_dataframe(sample_raw_df, max_drop_rate=0.5)
        beta = result[result["name"] == "Beta"]
        assert len(beta) == 1
        assert beta.iloc[0]["location"] == "Bangalore"

    def test_empty_input_raises(self):
        with pytest.raises(ValueError, match="empty"):
            preprocess_dataframe(pd.DataFrame(), max_drop_rate=0.5)

    def test_excessive_drop_rate_raises(self, sample_raw_df):
        with pytest.raises(ValueError, match="Drop rate"):
            preprocess_dataframe(sample_raw_df, max_drop_rate=0.01)

    def test_dedupes_same_venue_with_different_url_params(self):
        df = pd.DataFrame(
            {
                "url": [
                    "https://zomato.com/venue-a?context=1",
                    "https://zomato.com/venue-a?context=2",
                ],
                "address": ["1 Road, Bangalore", "1 Road, Bangalore"],
                "name": ["Venue A", "Venue A"],
                "rate": ["4.5/5", "4.0/5"],
                "cuisines": ["Indian", "Indian"],
                "approx_cost(for two people)": ["300", "300"],
                "location": ["Domlur", "Domlur"],
            }
        )
        result = preprocess_dataframe(df, max_drop_rate=0.5)
        assert len(result) == 1
        assert result.iloc[0]["rating"] == 4.5
