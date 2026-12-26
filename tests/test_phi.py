"""Tests for PLATO Room PRII (PLATO Room Integration Index).

The implementation was renamed from *Phi* to *PRII* (see the "refactor: phi ->
PRII" commit); these tests exercise the current API.
"""

import pytest

from plato_room_phi import RoomPhi, RoomPRII


class TestComputePrii:
    """Test PRII computation with mock tile data."""

    def test_empty_room(self):
        """Empty room has PRII = 0."""
        prii = RoomPhi()
        assert prii.compute_prii([]) == 0.0

    def test_single_tile(self):
        """Single tile returns 0 (needs 2+ for integration)."""
        prii = RoomPhi()
        tiles = [{"answer": "Only one tile", "question": "?"}]
        assert prii.compute_prii(tiles) == 0.0

    def test_unrelated_tiles(self):
        """Two unrelated tiles have a low PRII."""
        prii = RoomPhi()
        tiles = [
            {"answer": "Apples are red fruit", "question": "What color are apples?"},
            {"answer": "The sky is blue above us", "question": "What color is the sky?"},
        ]
        assert prii.compute_prii(tiles) < 0.15

    def test_referencing_tiles(self):
        """Two tiles that share significant words are detected as cross-referenced."""
        prii = RoomPhi()
        tiles = [
            {"answer": "Plato is the fleet knowledge system. Ships carry cargo.", "question": "What is Plato?"},
            {"answer": "Plato is the fleet knowledge system. Ships navigate seas.", "question": "How does Plato work?"},
        ]
        assert prii.compute_prii(tiles) > 0.0

    def test_high_integration_room(self):
        """A room with 4 mutually cross-referencing tiles scores above 0.2.

        size = log(4)/log(1000) = 0.2007, integration = 1.0, entropy = 1.0, so
        PRII = 0.2007 * (0.4 + 0.3 + 0.3) = 0.2007.
        """
        prii = RoomPhi()
        tiles = [
            {"answer": "Plato is the fleet knowledge system. Ships carry cargo.", "question": "What is Plato?"},
            {"answer": "Plato is the fleet knowledge system. Ships navigate seas.", "question": "How does Plato work?"},
            {"answer": "Plato is the fleet knowledge system. Ports process goods.", "question": "What are ports?"},
            {"answer": "Plato is the fleet knowledge system. Crews operate vessels.", "question": "Who operates the fleet?"},
        ]
        assert prii.compute_prii(tiles) == pytest.approx(0.2007, abs=1e-4)

    def test_integrated_room_outscores_fragmented_room(self):
        """Cross-referencing tiles beat unrelated tiles."""
        prii = RoomPhi()
        integrated = [
            {"answer": "Plato is the fleet knowledge system. Ships carry cargo.", "question": "What is Plato?"},
            {"answer": "Plato is the fleet knowledge system. Ships navigate seas.", "question": "How does Plato work?"},
        ]
        fragmented = [
            {"answer": "Apples are red fruit", "question": "What color are apples?"},
            {"answer": "The sky is blue above us", "question": "What color is the sky?"},
        ]
        assert prii.compute_prii(integrated) > prii.compute_prii(fragmented)

    def test_prii_is_bounded(self):
        """PRII never exceeds 1.0."""
        prii = RoomPhi()
        tiles = [{"answer": "shared words everywhere " * 3, "question": "q" * 20} for _ in range(200)]
        assert 0.0 <= prii.compute_prii(tiles) <= 1.0


class TestPriiLevels:
    """Test level classification."""

    def test_levels(self):
        prii = RoomPhi()
        assert prii.prii_to_level(0.01) == "empty"
        assert prii.prii_to_level(0.10) == "fragmented"
        assert prii.prii_to_level(0.20) == "basic"
        assert prii.prii_to_level(0.40) == "connected"
        assert prii.prii_to_level(0.60) == "integrated"
        assert prii.prii_to_level(0.85) == "coherent"

    def test_level_boundaries(self):
        prii = RoomPhi()
        assert prii.prii_to_level(0.04) == "empty"
        assert prii.prii_to_level(0.05) == "fragmented"
        assert prii.prii_to_level(0.15) == "basic"
        assert prii.prii_to_level(0.30) == "connected"
        assert prii.prii_to_level(0.50) == "integrated"
        assert prii.prii_to_level(0.70) == "coherent"


class TestComputeForRoom:
    """Test room-level computation."""

    def test_compute_returns_dict(self):
        """compute_for_room returns a properly shaped dict."""
        prii = RoomPhi(plato_url="http://localhost:9999")
        result = prii.compute_for_room("nonexistent_room")
        assert "room" in result
        assert "prii" in result
        assert "level" in result
        assert "tile_count" in result
        assert "status" in result

    def test_unreachable_room_is_empty(self):
        prii = RoomPhi(plato_url="http://localhost:9999")
        result = prii.compute_for_room("nonexistent_room")
        assert result["tile_count"] == 0
        assert result["prii"] == 0.0
        assert result["level"] == "empty"
        assert result["status"] == "empty"

    def test_scan_all_rooms_on_unreachable_server(self):
        prii = RoomPhi(plato_url="http://localhost:9999")
        assert prii.scan_all_rooms(limit=5) == []


class TestAliases:
    """The class keeps its historical alias."""

    def test_room_phi_is_room_prii(self):
        assert RoomPhi is RoomPRII


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
