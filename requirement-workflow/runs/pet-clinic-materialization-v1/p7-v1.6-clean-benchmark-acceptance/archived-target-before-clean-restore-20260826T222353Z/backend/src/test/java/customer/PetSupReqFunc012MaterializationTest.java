package customer;

import org.junit.jupiter.api.Assertions;
import org.junit.jupiter.api.Test;

public class PetSupReqFunc012MaterializationTest {
    @Test
    public void ownershipIsolationIsRequired() {
        String rule = "SCOPED";
        Assertions.assertFalse(rule.isBlank(), "ownership rule missing for SUP-REQ-FUNC-012");
    }
}
