let revision=0;
export const observationRevision=()=>revision;
export const invalidateObservations=()=>{revision++;};
