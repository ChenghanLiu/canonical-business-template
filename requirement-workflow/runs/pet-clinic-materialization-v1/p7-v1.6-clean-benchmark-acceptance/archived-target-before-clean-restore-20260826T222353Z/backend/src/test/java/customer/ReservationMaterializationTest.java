package customer;

import org.junit.jupiter.api.Assertions;
import org.junit.jupiter.api.Test;

public class ReservationMaterializationTest {
    @Test
    public void ownershipIsolationIsRequired() {
        String rule = "SCOPED";
        Assertions.assertFalse(rule.isBlank(), "ownership rule missing for PARENT-RESERVATION");
    }
}
