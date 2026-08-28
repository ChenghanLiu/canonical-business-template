package customer.repository;

import customer.domain.PetSupReqFunc014;
import java.util.List;
import java.util.Optional;

public interface PetSupReqFunc014Repository {
    Optional<PetSupReqFunc014> findById(Long id);
    List<PetSupReqFunc014> findVisibleToPrincipal(Long principalId, String scope);
    PetSupReqFunc014 save(PetSupReqFunc014 value);
}
