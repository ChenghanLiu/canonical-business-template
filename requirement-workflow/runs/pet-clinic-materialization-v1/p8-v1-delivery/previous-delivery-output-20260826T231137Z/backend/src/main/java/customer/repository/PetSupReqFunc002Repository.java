package customer.repository;

import customer.domain.PetSupReqFunc002;
import java.util.List;
import java.util.Optional;

public interface PetSupReqFunc002Repository {
    Optional<PetSupReqFunc002> findById(Long id);
    List<PetSupReqFunc002> findVisibleToPrincipal(Long principalId, String scope);
    PetSupReqFunc002 save(PetSupReqFunc002 value);
}
