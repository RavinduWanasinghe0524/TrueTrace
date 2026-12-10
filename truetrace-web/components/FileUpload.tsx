'use client';

import Image from 'next/image';
import { useEffect, useRef, useState } from 'react';
import type { InvestigationPurpose } from '@/lib/types';

const purposes = [
  ['general', 'General image'],
  ['product', 'Product photo'],
  ['damage', 'Damage claim'],
  ['receipt', 'Receipt'],
] as const;

export default function FileUpload({
  onAnalyze, pending, error,
}: {
  onAnalyze: (file: File, purpose: InvestigationPurpose) => void;
  pending: boolean;
  error: string;
}) {
  const input = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState('');
  const [purpose, setPurpose] = useState<InvestigationPurpose>('general');
  const [dragging, setDragging] = useState(false);
  const [fileError, setFileError] = useState('');
  const [submitted, setSubmitted] = useState(false);

  useEffect(() => {
    if (!file) return;
    const url = URL.createObjectURL(file);
    const update = requestAnimationFrame(() => setPreview(url));
    return () => {
      cancelAnimationFrame(update);
      URL.revokeObjectURL(url);
    };
  }, [file]);

  function chooseFile(next: File) {
    if (pending) return;
    setSubmitted(false);
    setPreview('');
    setFile(null);
    if (!['image/jpeg', 'image/png', 'image/jpg'].includes(next.type)) {
      setFileError('Choose a JPEG or PNG image.');
    } else if (next.size === 0 || next.size > 10 * 1024 * 1024) {
      setFileError(next.size === 0 ? 'This file is empty. Choose another image.' : 'Choose an image no larger than 10 MB.');
    } else {
      setFileError('');
      setFile(next);
    }
  }

  return (
    <form className="upload-panel" aria-labelledby="upload-heading" aria-describedby="upload-note" onSubmit={(event) => {
      event.preventDefault();
      if (file && !pending) {
        setSubmitted(true);
        onAnalyze(file, purpose);
      }
    }}>
      <h2 id="upload-heading" tabIndex={-1}>Upload an image</h2>
      <fieldset disabled={pending} className="purpose">
        <legend>What are you checking?</legend>
        <div className="purpose-options">
          {purposes.map(([value, label]) => (
            <label className="purpose-option" key={value}>
              <input type="radio" name="purpose" value={value} checked={purpose === value} onChange={() => setPurpose(value)} />
              <span>{label}</span>
            </label>
          ))}
        </div>
      </fieldset>

      <input ref={input} type="file" accept="image/jpeg,image/png" hidden onChange={(event) => {
        const chosen = event.currentTarget.files?.[0];
        if (chosen) chooseFile(chosen);
        event.currentTarget.value = '';
      }} />
      <div className="dropzone" data-dragging={dragging} onDragOver={(event) => {
        event.preventDefault();
        if (!pending) setDragging(true);
      }} onDragLeave={(event) => {
        if (!event.currentTarget.contains(event.relatedTarget as Node | null)) setDragging(false);
      }} onDrop={(event) => {
        event.preventDefault();
        setDragging(false);
        const dropped = event.dataTransfer.files[0];
        if (dropped) chooseFile(dropped);
      }}>
        {preview && file ? (
          <Image unoptimized src={preview} alt="Selected image preview" width={240} height={120} className="upload-preview" />
        ) : (
          <span className="upload-icon" aria-hidden="true">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"><path d="M12 16V4m-4 4 4-4 4 4M5 15v4a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-4" /></svg>
          </span>
        )}
        <button className="file-button" type="button" disabled={pending} onClick={() => input.current?.click()}>{file ? 'Choose a different image' : 'Choose a file'}</button>
        <p className="file-hint">{file ? file.name : 'or drop it here'}</p>
        <p className="file-constraints">JPEG or PNG · Up to 10 MB</p>
      </div>

      <div aria-live="polite" className="upload-status">
        {pending && <p>Checking your image…</p>}
      </div>
      {(fileError || (submitted && error)) && <p role="alert" className="upload-error">{fileError || error}</p>}
      <button className="button button-primary analyze-button" type="submit" disabled={!file || pending}>
        {pending ? 'Checking image…' : 'Analyze image'}
        <span aria-hidden="true">→</span>
      </button>
      <p id="upload-note" className="upload-note">Allow a few seconds for analysis. No account needed. The uploaded file itself isn’t saved.</p>
    </form>
  );
}
