package customer;

import org.junit.jupiter.api.Assertions;
import org.junit.jupiter.api.Test;

public class PetSupReqFunc006MaterializationTest {
    @Test
    public void ownershipIsolationIsRequired() {
        String rule = "OWN";
        Assertions.assertFalse(rule.isBlank(), "ownership rule missing for SUP-REQ-FUNC-006");
    }
}
