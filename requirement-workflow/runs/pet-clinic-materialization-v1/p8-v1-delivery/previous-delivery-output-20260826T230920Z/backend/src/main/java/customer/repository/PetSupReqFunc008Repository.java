package customer.repository;

import customer.domain.PetSupReqFunc008;
import java.util.List;
import java.util.Optional;

public interface PetSupReqFunc008Repository {
    Optional<PetSupReqFunc008> findById(Long id);
    List<PetSupReqFunc008> findVisibleToPrincipal(Long principalId, String scope);
    PetSupReqFunc008 save(PetSupReqFunc008 value);
}
