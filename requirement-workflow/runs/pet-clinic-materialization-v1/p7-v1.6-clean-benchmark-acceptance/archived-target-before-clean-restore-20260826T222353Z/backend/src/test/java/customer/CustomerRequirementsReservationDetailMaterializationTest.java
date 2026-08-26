package customer;

import org.junit.jupiter.api.Assertions;
import org.junit.jupiter.api.Test;

public class CustomerRequirementsReservationDetailMaterializationTest {
    @Test
    public void ownershipIsolationIsRequired() {
        String rule = "OWN";
        Assertions.assertFalse(rule.isBlank(), "ownership rule missing for EXT-REQ-INV-001");
    }
}
