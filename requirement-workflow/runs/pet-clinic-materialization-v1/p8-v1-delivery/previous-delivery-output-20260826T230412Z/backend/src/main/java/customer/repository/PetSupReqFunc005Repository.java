package customer.repository;

import customer.domain.PetSupReqFunc005;
import java.util.List;
import java.util.Optional;

public interface PetSupReqFunc005Repository {
    Optional<PetSupReqFunc005> findById(Long id);
    List<PetSupReqFunc005> findVisibleToPrincipal(Long principalId, String scope);
    PetSupReqFunc005 save(PetSupReqFunc005 value);
}
