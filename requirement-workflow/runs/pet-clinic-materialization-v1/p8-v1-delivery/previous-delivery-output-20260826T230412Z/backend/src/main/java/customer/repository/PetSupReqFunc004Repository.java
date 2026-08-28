package customer.repository;

import customer.domain.PetSupReqFunc004;
import java.util.List;
import java.util.Optional;

public interface PetSupReqFunc004Repository {
    Optional<PetSupReqFunc004> findById(Long id);
    List<PetSupReqFunc004> findVisibleToPrincipal(Long principalId, String scope);
    PetSupReqFunc004 save(PetSupReqFunc004 value);
}
